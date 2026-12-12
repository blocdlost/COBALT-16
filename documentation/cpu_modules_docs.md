# CPU input and output "modules":
## Basics

**What are modules**: Modules are subcircuits of the main CPU circuitry, inside Logisim Evolution. These custom circuit "packages", *modules* allow the user to meaningfully interact with the process that is running on the computer, by the `DSP` input and output instructions.

**How to use modules**: Currently, the UI (I/O port) of the computer is only available for 1 input and 1 output slot, however this will change in the future. For the meantime, the input port (that goes *inside* the CPU) should be linked up to a module's output pin, and the output port (that goes *outside* the CPU) should be linked up to a module's input pin. If bitsizes conflict with each other, adjust them with splitters. If the module contains a 'clock' or 'clk' pin, it should be connected to the CPU's own 'clk' port, so the module stays synchronized with the computer. If an *output* module contains an 'en' or 'enable' pin, it should be connected to the 'out_en' port of the computer, to synchronize when the process actually wants the output to register.

In this documentation, *input* and *output* modules will be separately discussed. Each module is explained via *purpose/function*, *appearance*, *pins*, *input* and *output specifications*, and the *circuit inside* the module.

## Output (display) modules

### 16-MBE
"Matrix Bitscreen Engine"

**Purpose/Function**: Essentially a matrix display driver to turn coordinate pointers with a specific value into the according screen result.
It also allows the process (program) to read individual pixels or entire rows back from the display to use further.

**Appearance**:

![16-mbe](docs-img/mbe16.png)

**Pins**:
- 'clk': Screen updates on trigger, specifically Rising Edge.
- 'enable': When On (1), allows the screen to update based on 'clk' and 'input'.
- 'input': Determines what will happen on/to the screen.
- 'reset': When On (1), all row registers are reset.
- right side, top to bottom 1st to 16th: Matrix display row outputs. Connect a 16x16 row format matrix display straight to the pins.
- 'value': When such input is specified, outputs the specified pixel's or row's current value.

**Input specifications**: 11 bits long, in the following encoding:
`rqxxxxyyyyv`
- 'r': "reset"; When 1, all row registers are reset.
- 'q': "query"; When 0, it plots the specified value to the pixel at coordinates (xxxx,yyyy). When 1 and "value" is 0, the 'value' pin inherits the value of the specified pixel at coordinates (xxxx,yyyy), and when 1 and "value" is 1, the 'value' pin inherits the value of the entire row at the specified (yyyy) coordinate.
- 'xxxx': "X coordinate"; Specifies the longitude of the pixel. In row specifications it is ignored. Origin point on right side.
- 'yyyy': "Y coordinate"; Specifies the latitude of the pixel/row. Origin point on top side.
- 'v': "value"; Specifies the pixel value to be plotted. In read query it determines whether to read a single pixel or the entire row.

**Example inputs**:
- `00110101101`: query 0: write, x: 13 (D), y: 6, value: 1 => Plots On pixel at (13,6)
- `01011010100`: query 1: read, x: 6, y: 10 (A), value: 0 => 'value' pin inherits value of pixel at (6,10)
- `10000000000`: reset: 1 => Screen resets, all pixels goes dark

**Inside circuit**:

![16-mbe-inside](docs-img/mbe16-inside.png)

-----

### 16-BBSE
"Buffered BitScreen Engine"

**Purpose/Function**: Works mostly the same way as 16-MBE, however instead of mainly writing pixels to the screen first, it plots them to a "buffer" layer, and then on a buffer command it sends everything in the "buffer" layer to the "screen" layer. This allows seamless pattern display without seeing each individual pixel getting plotted, one at a time.

**Appearance**:

![16-bbse](docs-img/bbse16.png)

**Pins**:
- 'clk': Screen updates on trigger, specifically Rising Edge.
- 'en': When On (1), allows the layers to update based on 'clk' and 'input'.
- 'input': Determines what will happen to the layers.
- 'reset': When On (1), clears both "buffer" and "screen" layers.
- 'value': On a "read" command input, the read row/pixel is inherited by this pin.
- rest (right side, bottom to top 1st-16th): "screen" layer external pins, connect a 16x16 row format matrix display here.

**Input specifications**: Overall 11 bits long; 3 bits long "command" and 8 bits long coordinates (x,y), in the following encoding:
`brvxxxxyyyy`
- 'b': "buffer": controls screen output and buffer registers
- 'r': "read/write": controls 'value' pin and buffer registers
- 'v': "value": adjusts instruction behavior
- 'x': "X coordinate": horizontal (longitude) specification; origin left
- 'y': "Y coordinate": vertical (latitude) specification; origin bottom

![commands](docs-img/bbse16commands.png)

**Example inputs**:
- `00101101011`: command 'ADD', x: 6, y: 11 (B) => Plots On pixel at (6,11) on buffer layer
- `10100000000`: command 'BUF' => Copies everything from buffer layer to screen layer
- `01100000110`: command 'SRW', y: 6 => 'value' pin inherits state of row at y=6 from screen layer
 
**Inside circuit**:

![16-bbse-inside](docs-img/bbse16-inside.png)

## Input modules

### 16-EKBM
"English KeyBoard Module"

**Purpose/Function**: A keyboard containing every letter in the standard English alphabet, 6 special characters and Space. The module's pins are designed in a way so every key pin can comfortably house one button, making it behave pretty much as a standard keyboard. The pins for each letter/special character are more or less ordered in a standard qwerty format.

**Appearance**:

Buttons included
(xm = exclamation mark: sp1; lp = left parenthesis: sp5; rp = right parenthesis: sp6; cm = comma: sp3; cl = colon: sp4; qm = question mark: sp2)

![16-ekbm-w-buttons](docs-img/ekbm16-buttons.png)

Without buttons

![16-ekbm](docs-img/ekbm16.png)

**Pins**:
- top left: 'key_out': Output pin, changes according to button pressed when enabled.
- middle left: 'key_pressed': When anything is pressed and keyboard is enabled, outputs On (1).
- bottom left: 'key_en': When Off (0), 'key_out' and 'key_pressed' do not change from button presses, and stay the default value.

**Outputs**: Overall 8 bits long, extend to 16 bits to reach input acceptance. When disabled ('key_en' = 0) or enabled but no button is pressed, 'key_out' inherits a value of 32 (0x20).
- buttons `qwertyuiopasdfghjklzxcvbnm`: 0-25 (0x0-0x19) in order, respectively (e.g. w => 0x1; x => 0x14)
- buttons `sp1` - `sp6`: 26-31 (0x1A-0x1F) in order, respectively (e.g. sp2 => 0x1B)
- button `spc` (space): 255 (0xFF)

**Inside circuit**:

![16-ekbm-inside](docs-img/ekbm16-inside.png)