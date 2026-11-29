//! Localization helper: replace string literals in a gpl-disasm JSON
//! chunk and re-encode it, relocating every absolute code reference.
//!
//! Usage:
//!   ru_transform <chunk.json> <plan.json> <out.bin> [map.json]
//!
//! plan.json:
//! {
//!   "strings": [{"offset": 23, "param": 1, "expr": 1, "value": "..."}],
//!   "targets": [{"offset": 100, "param": 0, "expr": 0, "value": 1234}]
//! }
//!
//! `strings` values are the raw 7-bit glyph bytes (already encoded for
//! the game font). `targets` are explicit operand rewrites for
//! cross-chunk `gpl global sub` call sites.

use std::collections::HashMap;
use std::fs;

use anyhow::{bail, Context, Result};
use gpl_asm::encode;
use gpl_disasm::{disassemble, DisasmResult, Expression, Instruction};
use serde::Deserialize;

#[derive(Debug, Deserialize)]
struct StringEdit {
    offset: usize,
    param: usize,
    expr: usize,
    value: String,
}

#[derive(Debug, Deserialize)]
struct TargetEdit {
    offset: usize,
    param: usize,
    expr: usize,
    value: u16,
}

#[derive(Debug, Default, Deserialize)]
struct Plan {
    #[serde(default)]
    strings: Vec<StringEdit>,
    #[serde(default)]
    targets: Vec<TargetEdit>,
}

fn target_positions(instr: &Instruction) -> Vec<(usize, usize)> {
    let mut out = Vec::new();
    match instr.opcode {
        // jump / local sub / if / else / while / wend / orelse
        0x12 | 0x13 | 0x3E | 0x3F | 0x63 | 0x64 | 0x29 => {
            if instr.params.first().map_or(false, |p| p.len() == 1) {
                out.push((0, 0));
            }
        }
        // ifcompare: value, target
        0x27 => {
            if instr.params.get(1).map_or(false, |p| p.len() == 1) {
                out.push((1, 0));
            }
        }
        // menu: [title] + N x (text, target, condition)
        0x48 => {
            let mut i = 2;
            while i < instr.params.len() {
                if instr.params[i].len() == 1 {
                    out.push((i, 0));
                }
                i += 3;
            }
        }
        _ => {}
    }
    out
}

fn expr_value(expr: &Expression) -> Option<u16> {
    match expr {
        Expression::Immediate14 { value } => Some(*value),
        _ => None,
    }
}

fn set_expr_value(expr: &mut Expression, value: u16) {
    if let Expression::Immediate14 { value: v } = expr {
        *v = value;
    }
}

fn main() -> Result<()> {
    let args: Vec<String> = std::env::args().collect();
    if args.len() < 4 {
        bail!("usage: ru_transform <chunk.json> <plan.json> <out.bin> [map.json]");
    }
    let chunk_path = &args[1];
    let plan_path = &args[2];
    let out_path = &args[3];
    let map_path = args.get(4);

    let mut result: DisasmResult = serde_json::from_str(
        &fs::read_to_string(chunk_path).context("read chunk json")?,
    )
    .context("parse chunk json")?;
    let plan: Plan =
        serde_json::from_str(&fs::read_to_string(plan_path).context("read plan")?)
            .context("parse plan")?;

    if !result.aligned {
        bail!("chunk is not aligned; refusing to re-encode");
    }

    let orig_offsets: Vec<usize> = result.instructions.iter().map(|i| i.offset).collect();
    let orig_total = result.total_bytes;

    // 1. Apply string edits.
    let mut by_offset: HashMap<usize, usize> = HashMap::new();
    for (i, ins) in result.instructions.iter().enumerate() {
        by_offset.insert(ins.offset, i);
    }
    for e in &plan.strings {
        let idx = *by_offset
            .get(&e.offset)
            .with_context(|| format!("no instruction at {:#x}", e.offset))?;
        let param = result.instructions[idx]
            .params
            .get_mut(e.param)
            .with_context(|| format!("no param {} at {:#x}", e.param, e.offset))?;
        let expr = param
            .get_mut(e.expr)
            .with_context(|| format!("no expr {} at {:#x}", e.expr, e.offset))?;
        match expr {
            Expression::ImmediateString { value, .. } => *value = e.value.clone(),
            _ => bail!("expression at {:#x} is not a string", e.offset),
        }
    }

    // 2. First encode pass. Branch/menu operands still hold the old
    //    offsets; the bytes are only used to discover the new layout.
    let bytes1 = encode(&result).context("encode pass 1")?;
    let r1 = disassemble(&bytes1);
    if r1.instructions.len() != result.instructions.len() {
        bail!(
            "instruction count changed: {} -> {}",
            result.instructions.len(),
            r1.instructions.len()
        );
    }
    let new_offsets: Vec<usize> = r1.instructions.iter().map(|i| i.offset).collect();

    // 3. old offset -> new offset, by instruction index.
    let mut map: HashMap<u16, u16> = HashMap::new();
    for (old, new) in orig_offsets.iter().zip(new_offsets.iter()) {
        if *old > u16::MAX as usize || *new > u16::MAX as usize {
            bail!("offset out of 16-bit range");
        }
        map.insert(*old as u16, *new as u16);
    }
    map.insert(orig_total as u16, r1.total_bytes as u16);

    // 4. Rewrite absolute references to the new layout.
    let mut r1 = r1;
    let mut unresolved = Vec::new();
    for ins in &mut r1.instructions {
        for (pi, ei) in target_positions(ins) {
            let Some(expr) = ins.params.get_mut(pi).and_then(|p| p.get_mut(ei)) else {
                continue;
            };
            let Some(old) = expr_value(expr) else { continue };
            match map.get(&old) {
                Some(new) => set_expr_value(expr, *new),
                None => unresolved.push((ins.offset, old)),
            }
        }
    }

    // 5. Explicit cross-chunk target rewrites.
    for t in &plan.targets {
        let idx = r1
            .instructions
            .iter()
            .position(|i| i.offset == t.offset)
            .with_context(|| format!("no instruction at {:#x}", t.offset))?;
        let expr = r1.instructions[idx]
            .params
            .get_mut(t.param)
            .and_then(|p| p.get_mut(t.expr))
            .with_context(|| format!("no param {}/{} at {:#x}", t.param, t.expr, t.offset))?;
        set_expr_value(expr, t.value);
    }

    // 6. Final encode and layout verification.
    let bytes2 = encode(&r1).context("encode pass 2")?;
    let r2 = disassemble(&bytes2);
    if !r2.aligned {
        bail!("re-encoded chunk does not disassemble cleanly");
    }
    let final_offsets: Vec<usize> = r2.instructions.iter().map(|i| i.offset).collect();
    if final_offsets != new_offsets {
        bail!("layout changed between passes");
    }

    fs::write(out_path, &bytes2).context("write output")?;

    if let Some(p) = map_path {
        let mut sorted: Vec<(u16, u16)> = map.into_iter().collect();
        sorted.sort();
        let json: Vec<(u16, u16)> = sorted;
        fs::write(p, serde_json::to_string(&json)?).context("write map")?;
    }

    eprintln!(
        "ok: {} instructions, {} bytes -> {} bytes, {} string edits, {} unresolved targets",
        result.instructions.len(),
        orig_total,
        bytes2.len(),
        plan.strings.len(),
        unresolved.len()
    );
    for (at, target) in unresolved.iter().take(10) {
        eprintln!("  unresolved target {target:#x} referenced at {at:#x}");
    }
    Ok(())
}
