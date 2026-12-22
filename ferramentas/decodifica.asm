; banco 60 em 0x8000: devolve em A a próxima letra da mensagem comprimida.
; ESQ e DIR: tabelas de 256; ESQ[c] = 0xFF se c é letra, senão c vale ESQ[c] DIR[c].
VAR	equ 0f39ah
NPILHA	equ 0f39bh
PILHA	equ 0f39ch
ESQ	equ 08800h
	org 08770h
	ld hl,(0e223h)
	ld a,h
	or l
	jr z,BUSCA
	ld a,(NPILHA)
	or a
	jr z,BUSCA
	dec a
	ld (NPILHA),a
	ld hl,PILHA
	add a,l
	ld l,a
	ld a,(hl)
	jr EXPANDE
BUSCA:	xor a
	ld (NPILHA),a
	call 0666ah		; a mensagem em 0xA000
	ld hl,(0e223h)
	ld d,h
	ld e,l
	inc hl
	ld (0e223h),hl
	ld hl,(0e225h)
	add hl,de
	ld a,(hl)
EXPANDE:
	ld h,ESQ/256
	ld l,a
	ld c,a
	ld a,(hl)
	inc a
	jr z,LETRA
	dec a
	ld d,a
	inc h
	ld b,(hl)
	ld a,(NPILHA)
	ld hl,PILHA
	add a,l
	ld l,a
	ld (hl),b
	ld hl,NPILHA
	inc (hl)
	ld a,d
	jr EXPANDE
LETRA:	ld a,c
	ret
	end
