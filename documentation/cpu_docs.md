# General Terminology & Knowledge
## About the software:

As this documentation is how the CPU is planned and simulated in Logisim Evolution, I feel as it would only be correct to lay down some ground principles and laws about how the software works.
These are only the very basics of the simulation, so I recommend checking out the [Github repository](https://github.com/logisim-evolution/logisim-evolution).

**Signals**: By default, Logisim Evo uses a 3 state signal system: *On* (1), *Off* (0), and *Unavailable* (U).
Unavailable (U) signal appears when the circuit or component cannot decide whether it should output On (1) or Off (0), as it lacks the necessary inputs.
In addition to Unavailable (U), there is also a signal type labelled as "E", which appears when there is a collision between On (0) and Off (1) signals or to differentiate from Unavailable (U). In the rest of this documentation this "E" signal will be referred to as *Unaccessible*.
When these signals collide (connect in a simple wire), different signal collisions will result in different final signals. If the signals colliding are the same, the result will stay the same as them. However, if an Off (0) or an On (1) signal collides with an Unavailable (U) signal, the more "defined" takes over, and the result will become On (1) or Off (0) respective to what was connected. Aforementioned Unaccessible (E) signal is a result of an On (1) and Off (0) signal colliding.

**Tunnels**: Tunnels with the same label share the same signal, essentially creating a wireless connection between multiple points globally across the circuit. Collisions are handled within tunnels in the standard way, differentiating inputs to tunnels with the same label will lead to collision results.
In the documentation much of the explanation will include labels of tunnels to picture what is happening, as if they would be variables in a program. These tunnels' labels will be referred to inside apostrophes '*like this*'.

## CPU circuitry main sections:

This part of the documentation lays the groundwork of what exists inside the CPU, and a simple definition of what its purpose is. Its entire procedure and how it works is explained in detail in a later section.

-----

**Registry**: Contains the 8 main *registers*, `rax`, `rbx`, `rcx`, `rdx`, `r1x`, `r2x`, `r3x` and `r4x`. Values stored in these registers are capable to have operations and procedures directly done with or to them.

![registry](docs-img/cpu_registry.png)

-----

**ALU**: Arithmetic and Logic Unit, capable of operations:
- Arithmetic addition
- Arithmetic subtraction
- Arithmetic multiplication
- Arithmetic division (integer)
- Bitwise logic AND
- Bitwise logic OR
- Bitwise logic XOR
- Bitwise logic NOT
- Bitshift logical right (referred to as down)
- Bitshift logical left (referred to as up)
- Flag: greater, lesser or equal
- Flag: is zero

These operations are to be carried out to one or two registers at a time.

![alu](docs-img/cpu_alu.png)

-----

**RIP and PROM**: RIP (*Instruction Pointer*), AKA the *Program Counter* counts once with each clock tick to point to the next *instruction* or *instruction section* to be executed. The PROM (*Program Read only Memory*) contains the 32 bit hexadecimal machine code line-by-line of the process/program that is being executed.
Essentially the RIP's current value is the address of the line that is being read from the PROM, and then being executed.

![rip](docs-img/cpu_rip.png)
![prom](docs-img/cpu_prom.png)

-----

**Instruction Decoding**: AKA *Instruction Control* or *Control Unit*, it uses logic circuitry to decode and decide the instruction read to it, and then uses Tunnels to control the rest of the processor by the provided instruction. In slightly more detail, it dissects each instruction into multiple smaller *instruction sections* to be executed individually before ordering the RIP to continue to the next instruction or instruction section.

![ins](docs-img/cpu_ins.png)

-----

**RAM**: Random Access Memory, storing values from registers or reading values from it into registers, essentially safekeeping values for later and further usage. It works based on an entry address, which points to where a value is going to be stored or is going to be read from, and an additional value to be stored if that is the instruction.
Unlike standard memory in most of computers, in this design it is split into 2 partitions: *program data* (D) and *external data* (E). Former is only to be accessed by the processor itself, from the latter values can be outputted onto the *output* pin/port of the CPU, or a value that is inputted at the *input* pin/port can be stored in this partition.

![ram](docs-img/cpu_ram.png)

-----

**Input/Output, UI**: As aforementioned in the *RAM* section, the CPU is capable of outputting values and to receive input values, either from/to entries in memory, or directly from/into registers. There currently are 2 display and 1 keyboard "modules" (see: module docs) to attach to any of the processor's 8 output and 8 input pins respectively and use as a custom UI for the program.

![io](docs-img/cpu_io.png)

-----

**"Capping" Structures**: This is not a usual part of a CPU, and it might be even somewhat revolutionary of what it does exactly. In x86_64 architectures each register can be accessed in different bit lengths other than the full 64 bits (e.g. rax), those being 32 (eax), 16 (ax), higher 8 (ah) and lower 8 (al). Instead of this preconfigured bit length accesses, these structures enable each register to be accessed starting from any of its 16 bits, in any lengths, allowing the process to configure registers bit-by-bit.
These large multiplexer arrays are what decides which bits of certain registers are allowed through unchanged, and which get locked or switched to another register's placeholder bits. There is a "capping" structure both at the input to registers and to the output of them, former moving and masking the input value to the specified bit range, latter sizing down and moving the value in the specified bit range to the correct position.
The exact specifications of the register "caps" are stored in the RCM (*Cap Memory*), which is then read at the desired place to access the register's bit range specification.

![cap_out](docs-img/cpu_cap_out.png)
![cap_in](docs-img/cpu_cap_in.png)

## CPU circuitry substructures:

## Program handling and Instruction process: