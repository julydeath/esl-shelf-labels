/* CH32V003F4P6: 16 KB flash (mapped at 0x00000000), 2 KB RAM */
ENTRY(_start)
MEMORY
{
    FLASH (rx)  : ORIGIN = 0x00000000, LENGTH = 16K
    RAM   (xrw) : ORIGIN = 0x20000000, LENGTH = 2K
}
SECTIONS
{
    .init : { KEEP(*(.init)) } > FLASH
    .text : { *(.text .text.*) *(.rodata .rodata.* .srodata .srodata.*) . = ALIGN(4); } > FLASH
    .data : { _sdata = .; *(.data .data.* .sdata .sdata.*) . = ALIGN(4); _edata = .; } > RAM AT > FLASH
    _sidata = LOADADDR(.data);
    .bss (NOLOAD) : { _sbss = .; *(.bss .bss.* .sbss .sbss.* COMMON) . = ALIGN(4); _ebss = .; } > RAM
    __global_pointer$ = ORIGIN(RAM) + 0x400;
    _eusrstack = ORIGIN(RAM) + LENGTH(RAM);
    /DISCARD/ : { *(.comment) *(.riscv.attributes) *(.note*) }
}
