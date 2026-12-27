// The stack is at the top of main memory, below the banks at 0xC000.
#pragma output REGISTER_SP = 0xBFE0
#pragma output CLIB_MALLOC_HEAP_SIZE = 0
#pragma output CLIB_STDIO_HEAP_SIZE = 0
#pragma output CLIB_EXIT_STACK_SIZE = 1
// The 16K banks run at 0xC000, as banks.mk sets for the pages.
#pragma output CRT_ORG_BANK_24 = 0xC000
#pragma output CRT_ORG_BANK_28 = 0xC000
