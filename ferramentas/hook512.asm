; rotinas do banco 1 (0x6000). Montar com pasmo; ver monta.py
VAR	equ 0f39ah		; banco da mensagem em curso (janela 0xA000)
LETRAS	equ 08770h		; DECODIFICA, no banco 60
	org 0666ah
MAPA:	push af
	ld a,(VAR)
	jp 041a3h
HOOK:	ld a,(0ca97h)
	or a
	jr nz,A50
	ld a,(0caafh)
	or a
	jr nz,A50
	ld a,(0ca01h)
	cp 4
	jr nz,A50
	call 0411dh
	jr LEE
A50:	call 04122h
LEE:	inc hl			; [b0][b1][banco][lo][hi]
	inc hl
	ld a,(hl)
	ld (VAR),a
	inc hl
	ld a,(hl)
	inc hl
	ld h,(hl)
	ld l,a
	jr MAPA
LENTA:	ld c,2
	jr LETRA
RAPIDA:	ld c,1
	jr LETRA
MUY:	ld c,4
LETRA:	ld hl,0e22dh
	ld a,(hl)
	and a
	jr nz,066c4h
	ld a,(0ca07h)
	and 030h
	jr z,066bah
	ld (hl),1
	ret
FIM:
	end
