; RUPATCH.COM — apply the Dark Sun Russian patch from real DOS.
; 16-bit real mode, 386+, no memory extender. Run in the game folder.
; Data: GPL.SDF RES.SDF CINE.SDF SEG.SDF DSUN.EDT
        cpu 386
        bits 16
        org 100h

start:
        mov     ax, cs
        mov     ds, ax
        mov     es, ax
        cld
        mov     dx, msg_banner
        call    puts

        mov     dx, d_gpl
        call    puts
        mov     si, t_gpl
        mov     di, p_gpl
        mov     bx, n_gpl
        mov     bp, b_gpl
        call    do_sdf
        jc      fatal

        mov     dx, d_res
        call    puts
        mov     si, t_res
        mov     di, p_res
        mov     bx, n_res
        mov     bp, b_res
        call    do_sdf
        jc      fatal

        mov     dx, d_cine
        call    puts
        mov     si, t_cine
        mov     di, p_cine
        mov     bx, n_cine
        mov     bp, b_cine
        call    do_sdf
        jc      fatal

        mov     dx, d_seg
        call    puts
        mov     si, t_seg
        mov     di, p_seg
        mov     bx, n_seg
        mov     bp, b_seg
        call    do_sdf
        jc      fatal

        mov     dx, d_exe
        call    puts
        call    do_exe
        jc      fatal
        mov     dx, msg_ok
        call    puts

        mov     dx, msg_done
        call    puts
        mov     ax, 4C00h
        int     21h

fatal:
        mov     dx, msg_fail
        call    puts
        mov     ax, 4C01h
        int     21h

; ---------------------------------------------------------------- SDF apply
; SI target, DI patch, BX temp, BP backup
do_sdf:
        mov     [t_name], si
        mov     [p_name], di
        mov     [n_name], bx
        mov     [b_name], bp

        mov     byte [step], '1'
        mov     dx, [p_name]
        call    open_r
        jc      .err
        mov     [ph], ax

        mov     byte [step], '2'
        mov     bx, ax
        mov     cx, 12
        mov     dx, hdr
        call    read_n
        jc      .err
        cmp     dword [hdr], 'SDF1'
        jne     .bad
        mov     ax, [hdr+4]
        mov     [old_lo], ax
        mov     ax, [hdr+6]
        mov     [old_hi], ax
        mov     ax, [hdr+8]
        mov     [new_lo], ax
        mov     ax, [hdr+10]
        mov     [new_hi], ax

        mov     byte [step], '3'
        mov     dx, [t_name]
        call    open_r
        jc      .err
        mov     [th], ax
        mov     byte [step], '4'
        mov     bx, ax
        call    file_size
        cmp     ax, [old_lo]
        jne     .size
        cmp     dx, [old_hi]
        jne     .size

        mov     byte [step], '5'
        call    backup_target
        jc      .err

        mov     byte [step], '6'
        mov     dx, [n_name]
        xor     cx, cx
        mov     ah, 3Ch
        int     21h
        jc      .err
        mov     [nh], ax

.op_loop:
        mov     byte [step], '7'
        mov     bx, [ph]
        mov     cx, 1
        mov     dx, opb
        mov     ah, 3Fh
        int     21h
        jc      .err
        test    ax, ax
        jz      .ops_done
        cmp     byte [opb], 'A'
        je      .add
        cmp     byte [opb], 'C'
        je      .copy
        jmp     .bad

.add:
        mov     bx, [ph]
        mov     cx, 4
        mov     dx, len_lo
        call    read_n
        jc      .err
        mov     ax, [ph]
        mov     [src_h], ax
        mov     ax, [nh]
        mov     [dst_h], ax
        call    copy
        jc      .err
        jmp     .op_loop

.copy:
        mov     byte [step], '5'
        mov     bx, [ph]
        mov     cx, 4
        mov     dx, off_lo
        call    read_n
        jc      .err
        mov     bx, [ph]
        mov     cx, 4
        mov     dx, len_lo
        call    read_n
        jc      .err
        mov     byte [step], '8'
        mov     bx, [th]
        mov     cx, [off_hi]
        mov     dx, [off_lo]
        xor     al, al
        mov     ah, 42h
        int     21h
        jc      .err
        mov     ax, [th]
        mov     [src_h], ax
        mov     ax, [nh]
        mov     [dst_h], ax
        call    copy
        jc      .err
        jmp     .op_loop

.ops_done:
        mov     bx, [nh]
        call    close
        mov     bx, [th]
        call    close
        mov     bx, [ph]
        call    close

        mov     byte [step], '8'
        mov     dx, [t_name]
        mov     ah, 41h
        int     21h
        jc      .err
        mov     dx, [n_name]
        mov     di, [t_name]
        mov     ah, 56h
        int     21h
        jc      .err
        mov     dx, msg_ok
        call    puts
        clc
        ret

.size:
        mov     dx, msg_size
        call    puts
        jmp     .err
.bad:
        mov     dx, msg_bad
        call    puts
.err:
        stc
        ret

; --------------------------------------------------------------- EXE edits
do_exe:
        mov     si, t_exe
        mov     bp, b_exe
        mov     [t_name], si
        mov     [b_name], bp
        call    backup_target
        jc      .err

        mov     byte [step], '1'
        mov     dx, e_name
        call    open_r
        jc      .err
        mov     [ph], ax
        mov     byte [step], '2'
        mov     bx, ax
        mov     cx, 8
        mov     dx, hdr
        call    read_n
        jc      .err
        cmp     dword [hdr], 'EDT1'
        jne     .bad
        mov     ax, [hdr+4]
        mov     [cnt_lo], ax
        mov     ax, [hdr+6]
        mov     [cnt_hi], ax

        mov     byte [step], '3'
        mov     dx, t_exe
        mov     ax, 3D02h
        int     21h
        jc      .err
        mov     [th], ax

.loop:
        mov     ax, [cnt_lo]
        or      ax, [cnt_hi]
        jz      .done
        mov     bx, [ph]
        mov     cx, 4
        mov     dx, off_lo
        call    read_n
        jc      .err
        mov     byte [step], '6'
        mov     bx, [ph]
        mov     cx, 1
        mov     dx, elen
        call    read_n
        jc      .err
        mov     byte [step], '7'
        mov     bx, [ph]
        xor     cx, cx
        mov     cl, [elen]
        mov     dx, expbuf
        call    read_n
        jc      .err

        mov     bx, [th]
        mov     cx, [off_hi]
        mov     dx, [off_lo]
        xor     al, al
        mov     ah, 42h
        int     21h
        jc      .err
        mov     bx, [th]
        xor     cx, cx
        mov     cl, [elen]
        mov     dx, buf
        call    read_n
        jc      .err
        mov     si, expbuf
        mov     di, buf
        xor     cx, cx
        mov     cl, [elen]
        repe    cmpsb
        jne     .bad

        mov     byte [step], '9'
        mov     bx, [ph]
        mov     cx, 1
        mov     dx, rlen
        call    read_n
        jc      .err
        mov     byte [step], 'A'
        mov     bx, [ph]
        xor     cx, cx
        mov     cl, [rlen]
        mov     dx, repbuf
        call    read_n
        jc      .err

        mov     bx, [th]
        mov     cx, [off_hi]
        mov     dx, [off_lo]
        xor     al, al
        mov     ah, 42h
        int     21h
        jc      .err
        mov     bx, [th]
        xor     cx, cx
        mov     cl, [rlen]
        mov     dx, repbuf
        call    write_n
        jc      .err

        sub     word [cnt_lo], 1
        sbb     word [cnt_hi], 0
        jmp     .loop

.done:
        mov     bx, [th]
        call    close
        mov     bx, [ph]
        call    close
        clc
        ret
.bad:
        mov     dx, msg_bad
        call    puts
.err:
        stc
        ret

; --------------------------------------------------------------- backup
backup_target:
        mov     dx, [b_name]
        mov     ax, 3D00h
        int     21h
        jnc     .exists
        mov     byte [step], 'a'
        mov     dx, [b_name]
        xor     cx, cx
        mov     ah, 3Ch
        int     21h
        jc      .err
        mov     [bk_h], ax
        mov     byte [step], 'b'
        mov     dx, [t_name]
        call    open_r
        jc      .err
        mov     [th2], ax
        mov     byte [step], 'c'
        mov     bx, ax
        call    file_size
        mov     [len_lo], ax
        mov     [len_hi], dx
        mov     bx, [th2]
        xor     cx, cx
        xor     dx, dx
        xor     al, al
        mov     ah, 42h
        int     21h
        mov     byte [step], 'd'
        mov     ax, [th2]
        mov     [src_h], ax
        mov     ax, [bk_h]
        mov     [dst_h], ax
        call    copy
        jc      .err
        mov     byte [step], 'e'
        mov     bx, [th2]
        call    close
        mov     bx, [bk_h]
        call    close
        clc
        ret
.exists:
        mov     bx, ax
        call    close
        clc
        ret
.err:
        stc
        ret

; --------------------------------------------------------------- copy bytes
; src_h, dst_h, len_lo:len_hi
copy:
        mov     ax, [len_lo]
        or      ax, [len_hi]
        jz      .done
        mov     cx, 8192
        cmp     word [len_hi], 0
        jne     .full
        cmp     word [len_lo], 8192
        jae     .full
        mov     cx, [len_lo]
.full:
        mov     [chunk], cx
        mov     byte [step], 'r'
        mov     bx, [src_h]
        mov     cx, [chunk]
        mov     dx, buf
        mov     ah, 3Fh
        int     21h
        jc      .err
        test    ax, ax
        jz      .err
        mov     [got], ax
        mov     byte [step], 's'
        mov     bx, [dst_h]
        mov     cx, ax
        mov     dx, buf
        mov     ah, 40h
        int     21h
        jc      .err
        cmp     ax, [got]
        jne     .err
        mov     byte [step], 't'
        mov     ax, [got]
        sub     [len_lo], ax
        sbb     word [len_hi], 0
        jmp     copy
.done:
        clc
        ret
.err:
        stc
        ret

; --------------------------------------------------------------- file size
; BX handle -> DX:AX
file_size:
        xor     cx, cx
        xor     dx, dx
        mov     ax, 4202h
        int     21h
        ret

; --------------------------------------------------------------- read/write
; BX handle, CX count, DX buffer
read_n:
        mov     di, cx
.loop:
        test    di, di
        jz      .ok
        mov     cx, di
        mov     ah, 3Fh
        int     21h
        jc      .err
        test    ax, ax
        jz      .err
        add     dx, ax
        sub     di, ax
        jmp     .loop
.ok:
        clc
        ret
.err:
        stc
        ret

write_n:
        mov     di, cx
.loop:
        test    di, di
        jz      .ok
        mov     cx, di
        mov     ah, 40h
        int     21h
        jc      .err
        test    ax, ax
        jz      .err
        add     dx, ax
        sub     di, ax
        jmp     .loop
.ok:
        clc
        ret
.err:
        stc
        ret

; --------------------------------------------------------------- helpers
open_r:
        mov     ax, 3D00h
        int     21h
        ret

close:
        mov     ah, 3Eh
        int     21h
        ret

puts:
        mov     ah, 09h
        int     21h
        ret

print_hex:
        shl     edx, 16
        mov     dx, ax
        mov     eax, edx
        mov     [hv], eax
        mov     cx, 8
.loop:
        rol     eax, 4
        push    eax
        and     al, 0Fh
        add     al, '0'
        cmp     al, '9'
        jbe     .p
        add     al, 7
.p:
        mov     dl, al
        mov     ah, 02h
        int     21h
        pop     eax
        loop    .loop
        ret

; --------------------------------------------------------------- strings
t_gpl   db 'GPLDATA.GFF',0
p_gpl   db 'GPL.SDF',0
n_gpl   db 'GPL.NEW',0
b_gpl   db 'GPL.BAK',0
t_res   db 'RESOURCE.GFF',0
p_res   db 'RES.SDF',0
n_res   db 'RES.NEW',0
b_res   db 'RES.BAK',0
t_cine  db 'CINE.GFF',0
p_cine  db 'CINE.SDF',0
n_cine  db 'CINE.NEW',0
b_cine  db 'CINE.BAK',0
t_seg   db 'SEGOBJEX.GFF',0
p_seg   db 'SEG.SDF',0
n_seg   db 'SEG.NEW',0
b_seg   db 'SEG.BAK',0
t_exe   db 'DSUN.EXE',0
e_name  db 'DSUN.EDT',0
b_exe   db 'DSUN.BAK',0

d_gpl   db 'GPLDATA.GFF: $'
d_res   db 'RESOURCE.GFF: $'
d_cine  db 'CINE.GFF: $'
d_seg   db 'SEGOBJEX.GFF: $'
d_exe   db 'DSUN.EXE: $'
msg_banner db 'Dark Sun RU patch 1.0',13,10,'$'
msg_done   db 13,10,'Done.',13,10,'$'
msg_fail   db 13,10,'FAILED. See message above.',13,10,'$'
msg_size   db 'wrong file size.$'
msg_bad    db 'bad patch or file data.$'
msg_at     db ' at step $'
msg_ok     db 'ok',13,10,'$'
msg_nl     db 13,10,'$'
msg_err    db 'err $'
errcode    dw 0
hv         dd 0
step       db '?'

hdr     times 12 db 0
opb     db 0
elen    db 0
rlen    db 0
src_h   dw 0
dst_h   dw 0
th      dw 0
th2     dw 0
ph      dw 0
nh      dw 0
bk_h    dw 0
chunk   dw 0
got     dw 0
len_lo  dw 0
len_hi  dw 0
off_lo  dw 0
off_hi  dw 0
old_lo  dw 0
old_hi  dw 0
new_lo  dw 0
new_hi  dw 0
cnt_lo  dw 0
cnt_hi  dw 0
t_name  dw 0
p_name  dw 0
n_name  dw 0
b_name  dw 0
expbuf  times 256 db 0
repbuf  times 256 db 0
buf     times 8192 db 0
