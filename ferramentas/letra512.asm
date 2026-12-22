; no lugar da leitura de letra em p01:66C4 (14 bytes)
	org 066c4h
	call POE60
	call 08770h
	jr 066d2h
POE60:	push af
	ld a,60
	jp 0422ch
	end
