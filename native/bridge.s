.syntax unified
.arm
.fpu vfpv3
.text
.global dispatch_bridge
.global pan_bridge
dispatch_bridge:
 add r0,r4,#12
 mov r1,#10
 mov r2,r5
 ldr ip,=0x34258
 blx ip
 ldr pc,=0x332f0
pan_bridge:
 push {r4-r8,lr}
 sub sp,sp,#72
 mov r4,r0
 mov r5,r2
 cmp r5,#0
 beq done
 ldr r0,[r4,#0x24]
 cmp r0,#0
 beq done
 add r8,r5,#40
 add r6,sp,#32
 mov r7,#4
copy:
 ldrd r2,r3,[r8],#8
 strd r2,r3,[r6],#8
 subs r7,r7,#1
 bne copy
 ldr r0,[r5,#76]
 vmov s0,r0
 vcvt.f64.s32 d0,s0
 vstr d0,[sp,#64]
 add r8,sp,#32
 add r6,sp,#8
 mov r7,#5
numbers:
 ldr r0,[r4,#16]
 ldrd r2,r3,[r8],#8
 ldr ip,=0x1ff20
 blx ip
 str r0,[r6],#4
 subs r7,r7,#1
 bne numbers
 add r0,sp,#8
 str r0,[sp]
 mov r0,#0
 str r0,[sp,#4]
 ldr r0,[r4,#16]
 ldr r1,[r4,#36]
 ldr r2,[r4,#12]
 mov r3,#5
 ldr ip,=0x2118c
 blx ip
done:
 add sp,sp,#72
 pop {r4-r8,pc}
.ltorg
.global release_bridge
release_bridge:
 ldr r3,[r4,#76]
 cmp r3,#0
 bne release_coords
 ldrb r3,[r4,#8]
 cmp r3,#0
 bne release_coords
 str r3,[r4,#28]
 ldr pc,=0x2c30c
release_coords:
 vldr s0,[r11,#-52]
 vcvt.f64.s32 d16,s0
 vadd.f64 d16,d8,d16
 vstr d16,[r4,#56]
 vldr s0,[r11,#-60]
 vcvt.f64.s32 d16,s0
 vadd.f64 d16,d9,d16
 vstr d16,[r4,#64]
 mov r3,#0
 ldr pc,=0x2c1c4
.ltorg
