# ASSEMBLER FOR CUSTOM 16 BIT CPU (COBALT-16) ASSEMBLY LANGUAGE 
#
# MOV ART LGC JMP IDC CAP SHF MEM DSP END

# Error strings, error list setup

inserror = " [ERROR] Incorrect instruction: opCodeError "                  #opcode is not recognized
lenerror = " [ERROR] Incorrect instruction: lengthError "                  #the length of the line itself falls out of a possible instruction boundary
stxerror = " [ERROR] Incorrect instruction: syntaxError "                  #wrong syntax is used for the current configuration
argerror = " [ERROR] Incorrect instruction argument(s): argumentError "    #general argument is incorrectly given
regerror = " [ERROR] Incorrect instruction argument(s): registerError "    #the register argument is not recognized
valerror = " [ERROR] Incorrect instruction argument(s): valueError "       #the value given in the argument reaches beyond its bitlimit

errorList = []
errors = []

# Tools

def register(reg):
    """Converts registers rax-r4x into their 4-bit format\n
    Returns binary, signed or unsigned decimal and hexadecimal values unchanged\n
    Returns N/A,empty when empty value is inputted and returns N/A in all other cases"""
    match reg:
        case "rax":
            return "R0000"
        case "rbx":
            return "R0001"
        case "rcx":
            return "R0010"
        case "rdx":
            return "R0011"
        case "r1x":
            return "R0100"
        case "r2x":
            return "R0101"
        case "r3x":
            return "R0110"
        case "r4x":
            return "R0111"
        case _:
            if reg.isdecimal() or reg[0:2] == "0b" or reg[0:2] == "0x" or (reg[1:].isdecimal() and reg[0] == "-"):
                return reg
            elif reg == "":
                return "N/A,empty"
            else:
                return "N/A"

def exactbit(val, bits):
    """Returns a binary string with exact specified bit length from a decimal value\n
    int => bin(length=bits)"""
    val = bin(int(val))[2:]
    return val.zfill(bits)
    #val = int(val)
    #val = bin(val)[2:len(bin(val))]
    #val = (bits-len(val))*"0"+str(val)
    #return val

def convbases(value):
    """Converts binary and hexadecimal values into decimal\n
    Returns signed and unsigned decimal values unchanged\n
    Returns N/A with specification on wrong digits used in specified base, not recognized base and if input is already N/A"""
    if value[0:2] == "0b": # binary
        try:
            return int(value, 2)
        except ValueError:
            return "N/A,digit" # wrong digit, did not use 1 or 0
    elif value[0:2] == "0x": # hexadecimal
        try:
            return int(value, 16)
        except ValueError:
            return "N/A,digit" # wrong digit, did not use 0-9, a-f
    elif value.isdecimal() or value[1:].isdecimal() and value[0] == "-": # decimal
        return value
    elif value == "N/A": # not available
        return "N/A,def" # wrong definition, the given value was already not available
    else: # incorrectly defined
        return "N/A,base" # wrong base is used / is not recognized

def mkerror(errorstr, message):
    """Creates an error in the error list from the specified error string with an explanatory message\n
    Returns N/A"""
    errors.append(str(lineNo+1)+errorstr+"- "+message+"\n")
    return "N/A"

def twoscomp(value, bits):
    """Applies two's complement to a value in the specified bit length, returns binary equivalent"""
    if int(value) >= 0 or str(value).isdecimal():
        return value
    else:
        fval = 2**(int(bits)-1)
        return int(value)+2*fval

# Decoding (per instruction) | todo: attach incorrect argument to error explanation as well

def InstMov(contents):
    """'MOV' - Move instruction | Opcode '0000'\n
    Syntax A: MOV rg1 rg2
    > Copies value from rg2 into rg1.\n
    Syntax B: MOV reg val
    > Moves value into reg. """
    if len(contents) != 3:
        return mkerror(lenerror, "incorrect amount of arguments")
    else:
        movDest = contents[1]
        movSta = contents[2]

        if convbases(register(movSta)) == "N/A,base": # movSta is a register
            movSta = register(movSta) # R0001 - R0111
        elif convbases(register(movSta)) == "N/A,digit": #movSta is a value, but incorrectly defined in it's base
            movSta = "N/A,digit"
        elif convbases(register(movSta)) == "N/A,def": #movSta is given incorrectly, not available at all
            movSta = "N/A,def"
        else: #movSta is a value (binary, hexadecimal, decimal) and is correctly given and avilable
            movSta = convbases(movSta) # 0 - 65535

        movDest = register(movDest)

        if movSta == "N/A,def":
            return mkerror(argerror, "second argument unrecognizable")
        elif movDest == "N/A":
            return mkerror(regerror, "destination register unrecognizable")
        elif movSta == "N/A,digit":
            return mkerror(valerror, "value incorrectly defined")
        elif str(movSta)[0] == "R": # if MOV A. (start -> dest)
            return "0000"+"0"+movDest[1:5]+movSta[1:5]+19*"0"
        elif int(movSta) > 65535 or int(movSta) < -32768:
            return mkerror(valerror, "value defined is out of bounds")
        else: # if MOV B. (value -> dest)
            movSta = exactbit(twoscomp(movSta, 16), 16)
            return "0000"+"1"+movDest[1:5]+movSta+7*"0"

def InstArt(contents):
    """'ART' - Arithmetic instruction | Opcode '0001'\n
    Syntax: ART op rg1 rg2
    > Completes the requested arithmetic operation on the values in registers, and stores in rg1.\n
    > Additional results are stored in register 'r4x'."""
    if len(contents) != 4:
        return mkerror(lenerror, "incorrect amount of arguments")
    else:
        artIns = contents[1]
        artDest = contents[2]
        artOp = contents[3]

        match artIns:
            case "add":
                artIns = "00"
            case "sub":
                artIns = "01"
            case "mul":
                artIns = "10"
            case "div":
                artIns = "11"
            case _:
                artIns = "N/A,op"

        artDest = register(artDest)
        artOp = register(artOp)

        if artIns == "N/A,op":
            return mkerror(argerror, "arithmetic operation unrecognizable")
        elif artDest == "N/A" or artDest[0] != "R":
            return mkerror(regerror, "main operand register unrecognizable")
        elif artOp == "N/A" or artOp[0] != "R":
            return mkerror(regerror, "secondary operand register unrecognizable")
        else:
            return "0001"+artIns+artDest[1:]+artOp[1:]+"0"*18

def InstLgc(contents):
    """'LGC' - Logic instruction | Opcode '0010'\n
    Syntax: LGC op rg1 rg2
    > Completes the requested logic operation on the values in registers, and stores in rg1.\n
    Special syntax: LGC op reg
    > If the logic operation is only done on one register, no others should be given. Result is stored in the original register."""
    if len(contents) != 4 and len(contents) != 3:
        return mkerror(lenerror, "incorrect amount of arguments")
    else:
        lgcIns = contents[1]
        lgcDest = contents[2]
        try:
            lgcOp = contents[3]
        except IndexError:
            lgcOp = "N/A,omit"

        match lgcIns:
            case "and":
                lgcIns = "00"
            case "or":
                lgcIns = "01"
            case "xor":
                lgcIns = "10"
            case "not":
                lgcIns = "11"
            case _:
                lgcIns = "N/A,op"

        lgcDest = register(lgcDest)

        if lgcIns == "11":
            if lgcOp != "N/A,omit":
                return mkerror(stxerror, "'LGC not' syntax does not require secondary operand register")
            elif lgcDest == "N/A" or lgcDest[0] != "R":
                return mkerror(regerror, "main operand register unrecognizable")
            else:
                return "0010"+lgcIns+lgcDest[1:]+22*"0"
        elif lgcIns == "00" or lgcIns == "01" or lgcIns == "10":
            if lgcOp == "N/A,omit":
                return mkerror(stxerror, "'LGC and/or/xor' syntax requires secondary operand register")
            else:
                lgcOp = register(lgcOp)
                if lgcDest == "N/A" or lgcDest[0] != "R":
                    return mkerror(regerror, "main operand register unrecognizable")
                elif lgcOp == "N/A" or lgcOp[0] != "R":
                    return mkerror(regerror, "secondary operand register unrecognizable")
                else:
                    return "0010"+lgcIns+lgcDest[1:]+lgcOp[1:]+18*"0"
        else:
            return mkerror(argerror, "logic operation unrecognizable")

def InstJmp(contents):
    """'JMP' - Jump instruction | Opcode '0011'\n
    Syntax A: JMP val cond rg1 rg2
    > Jumps to specified line (may be based on it's own line address) if the condition is true/false for the registers in order.\n
    Syntax B: JMP val IMD
    > Jumps to specified line (may be based on it's own line address)."""
    if len(contents) != 3 and len(contents) != 5:
        return mkerror(lenerror, "incorrect amount of arguments")
    else:
        jmpAddr = contents[1]

        if jmpAddr[1:len(jmpAddr)].isdecimal() or jmpAddr.isdecimal(): #converting address | or operator needed if address is single digit
            if jmpAddr[0] == "+": #dynamic -> static
                jmpAddr = int(jmpAddr) + lineNo
            elif jmpAddr[0] == "-": #dynamic -> static
                jmpAddr = lineNo + int(jmpAddr) 
            if int(jmpAddr) > 8191 or int(jmpAddr) < 0:
                jmpAddr = "N/A,val" #returns valerror
            else:
                jmpAddr = exactbit(jmpAddr, 13)
        else:
            jmpAddr = "N/A,arg" #returns argerror

        jmpCnd = contents[2]
        jmpCnd1 = ""
        jmpCnd2 = ""
        jmpCnd3 = ""
        jmpV0 = False

        jmpRg1 = ""
        jmpRg2 = ""

        if jmpCnd == "imd" and len(contents) == 3: #if immediate, registers do not need changing; the entire rest of the instruction is represented
            jmpCnd = "100000000000000"
        elif jmpCnd == "imd" and len(contents) != 3:
            jmpCnd = "N/A,imdstx"
        elif jmpCnd != "imd" and len(contents) == 3:
            jmpCnd = "N/A,stx"
        else:
            match jmpCnd[0]: #is_zero
                case "n":
                    jmpCnd1 = "0"
                case "y":
                    jmpCnd1 = "1"
                case "x":
                    jmpCnd1 = "0"
                    jmpV0 = True
                case _:
                    jmpCnd1 = "N/A"
            match jmpCnd[1]: #comp
                case "=":
                    jmpCnd2 = "00"
                case ">":
                    jmpCnd2 = "01"
                case "<":
                    jmpCnd2 = "10"
                case _:
                    jmpCnd2 = "N/A"
            match jmpCnd[2]: #true/false
                case "t":
                    jmpCnd3 = "1"
                case "f":
                    jmpCnd3 = "0"
                case _:
                    jmpCnd3 = "N/A"
            if jmpCnd1 == "N/A" or jmpCnd2 == "N/A" or jmpCnd3 == "N/A" or len(jmpCnd) != 3:
                jmpCnd = "N/A" #returns argerror
            elif jmpV0:
                jmpCnd = "001"+jmpCnd1+jmpCnd2+jmpCnd3
            else:
                jmpCnd = "000"+jmpCnd1+jmpCnd2+jmpCnd3

            if len(contents) == 5: #only needed if not immediate
                jmpRg1 = register(contents[3])
                jmpRg2 = register(contents[4])
            else:
                jmpRg1 = "N/A" #returns regerror
                jmpRg2 = "N/A" #returns regerror

        if jmpAddr == "N/A,arg": #error checks
            return mkerror(argerror, "line address unrecognizable")
        elif jmpCnd == "N/A":
            return mkerror(argerror, "jump condition unrecognizable")
        elif jmpAddr == "N/A,val":
            return mkerror(valerror, "line address out of bounds")
        elif jmpCnd == "N/A,imdstx":
            return mkerror(stxerror, "immediate 'JMP' instruction does not require any registers")
        elif jmpCnd == "N/A,stx":
            return mkerror(stxerror, "non-immediate 'JMP' instruction requires 2 registers")
        elif jmpRg1 == "N/A" or convbases(jmpRg1)[0:3] != "N/A":
            return mkerror(regerror, "first comparable register unrecognizable")
        elif jmpRg2 == "N/A" or convbases(jmpRg2)[0:3] != "N/A":
            return mkerror(regerror, "second comparable register unrecognizable")
        else:
            return "0011"+jmpAddr+jmpCnd+jmpRg1[1:]+jmpRg2[1:]

def InstIdc(contents):
    """'IDC' - Increment/Decrement instruction | Opcode '0100'\n
    Syntax: IDC dir reg
    > Adds/Subtracts 1 from the value of the register."""
    if len(contents) != 3:
        return mkerror(lenerror, "incorrect amount of arguments")
    else:
        idcDir = contents[1]
        idcReg = contents[2]

        match idcDir:
            case "inc":
                idcDir = "1"
            case "dec":
                idcDir = "0"
            case _:
                idcDir = "N/A"

        idcReg = register(idcReg)

        if idcDir == "N/A":
            return mkerror(argerror, "in/decrement direction unrecognizable")
        elif idcReg == "N/A" or idcReg[0] != "R":
            return mkerror(regerror, "register unrecognizable")
        else:
            return "0100"+idcDir+idcReg[1:]+23*"0"

def InstCap(contents):
    """'CAP' - Bitcap/Bitmask instruction | Opcode '0101'\n
    Syntax: CAP reg beg len
    > Until further update, locks the register's available bitsize to beginning and length."""
    if len(contents) != 4:
        return mkerror(lenerror, "incorrect amount of arguments")
    else:
        capReg = register(contents[1])
        capBgn = contents[2]
        capLen = contents[3]

        try:
            capBgn = int(capBgn, 16)
            if capBgn > 15 or capBgn < 0:
                capBgn = "N/A,val"
            else:
                capBgn = exactbit(capBgn, 4)
        except ValueError:
            capBgn = "N/A,base"

        try:
            capLen = int(capLen)
            if capLen > 15 or capLen < 0:
                capLen = "N/A,val"
            else:
                capLen = exactbit(capLen, 4)
        except ValueError:
            capLen = "N/A,base"

        if capReg == "N/A" or capReg[0] != "R":
            return mkerror(regerror, "register unrecognizable")
        elif capBgn == "N/A,base":
            return mkerror(argerror, "bitcap beginning bit unrecognizable")
        elif capBgn == "N/A,val":
            return mkerror(valerror, "bitcap beginning bit out of range")
        elif capLen == "N/A,base":
            return mkerror(argerror, "bitcap length unrecognizable")
        elif capLen == "N/A,val":
            return mkerror(valerror, "bitcap length out of range")
        else:
            return "0101"+capReg[1:]+capBgn+capLen+16*"0"

def InstShf(contents):
    """'SHF' - Bitshift instruction | Opcode '0110'\n
    Syntax: SHF reg dir val
    > Shifts the value in register in the requested direction in the requested amount of bits."""
    if len(contents) != 4:
        return mkerror(lenerror, "incorrect amount of arguments")
    else:
        shfReg = register(contents[1])

        match contents[2]:
            case "dwn":
                shfDir = "0"
            case "up":
                shfDir = "1"
            case _:
                shfDir = "N/A"

        try:
            shfVal = int(contents[3])
            if shfVal > 15:
                shfVal = "N/A,val"
        except ValueError:
            shfVal = "N/A,err"

        if shfReg == "N/A" or shfReg[0] != "R":
            return mkerror(regerror, "register unrecognizable")
        elif shfDir == "N/A":
            return mkerror(argerror, "shift direction unrecognizable")
        elif shfVal == "N/A,err":
            return mkerror(argerror, "shift value unrecognizable")
        elif shfVal == "N/A,val":
            return mkerror(valerror, "shift value out of range")
        else:
            shfVal = exactbit(shfVal, 4)
            return "0110"+shfReg[1:]+shfDir+shfVal+19*"0"

def InstMem(contents):
    """'MEM' - Memory (access) instruction | Opcode '0111'\n
    Syntax A: MEM part,inst rg1 rg2
    > Stores value of rg1 into / Reads value into rg1 from address of memory at specified partition, supplied by rg2.\n
    Syntax B: MEM DMP addr val
    > Stores ('dumps') value into memory at address."""
    if len(contents) != 4:
        return mkerror(lenerror, "incorrect amount of arguments")
    elif contents[1] == "dmp": # memory dump
        dmpAddr = contents[2]
        dmpVal = contents[3]

        if len(dmpAddr) == 3: # address conversion
            try:
                dmpAddr = int(dmpAddr, 16)
                if dmpAddr > 2047:
                    dmpAddr = "N/A,val"
                else:
                    dmpAddr = exactbit(dmpAddr, 11)
            except ValueError:
                dmpAddr = "N/A,err"
        else:
            dmpAddr = "N/A,len"

        dmpVal = convbases(dmpVal)

        if dmpAddr == "N/A,len":
            return mkerror(argerror, "invalid address length")
        elif dmpAddr == "N/A,err":
            return mkerror(argerror, "address unrecognizable")
        elif dmpAddr == "N/A,val":
            return mkerror(valerror, "address value out of bounds")
        elif dmpVal == "N/A,digit":
            return mkerror(argerror, "dump value incorrectly defined within its base")
        elif dmpVal == "N/A,def" or dmpVal == "N/A,base":
            return mkerror(argerror, "dump value unrecognizable")
        else:
            dmpVal = exactbit(twoscomp(dmpVal, 16), 16)
            return "0111"+dmpAddr+dmpVal+"1"

    else: # standard memory access
        match contents[1][0]: #program data & external data
            case "d":
                memPlc = "0"
            case "e":
                memPlc = "1"
            case _:
                memPlc = "N/A"
        match contents[1][1:]: #read and store
            case "re":
                memIns = "0"
            case "st":
                memIns = "1"
            case _:
                memIns = "N/A"

        memRg1 = register(contents[2])
        memRg2 = register(contents[3])

        if memPlc == "N/A":
            return mkerror(argerror, "memory partition unrecognizable")
        elif memIns == "N/A":
            return mkerror(argerror, "memory command unrecognizable")
        elif memRg1 == "N/A" or memRg1[0] != "R":
            return mkerror(regerror, "value register unrecognizable")
        elif memRg2 == "N/A" or memRg2[0] != "R":
            return mkerror(regerror, "address register unrecognizable")
        else:
            return "0111"+memPlc+memIns+memRg1[1:]+memRg2[1:]+17*"0"+"1"

def InstDsp(contents):
    """'DSP' - Display/IO access instruction | Opcode '1000'\n
    Syntax: DSP way reg (IMD)
    > Stores inputted value into/Outputs value of entry at address of memory (external data partition), supplied by register.\n
    > If 'immediate' is toggled, it interacts with register directly, instead of memory."""
    if len(contents) != 3 and len(contents) != 4:
        return mkerror(lenerror, "incorrect amount of arguments")
    else:
        dspIO = contents[1]
        dspReg = register(contents[2])
        try:
            dspImd = contents[3]
            match dspImd:
                case "imd":
                    dspImd = "1"
                case _:
                    dspImd = "N/A,arg"
        except IndexError:
            dspImd = "0"

        match dspIO:
            case "inp":
                dspIO = "1"
            case "out":
                dspIO = "0"
            case _:
                dspIO = "N/A,arg"

        if dspIO == "N/A,arg":
            return mkerror(argerror, "dataflow way unrecognizable")
        elif dspReg == "N/A" or dspReg[0] != "R":
            return mkerror(regerror, "address register unrecognizable")
        elif dspImd == "N/A,arg":
            return mkerror(argerror, "immediate argument unrecognizable")
        else:
            return "1000"+dspIO+dspReg[1:]+dspImd+(22*"0")

def InstCfg(contents):
    """'CFG' - Configure ports instruction | Opcode '1001'\n
    Syntax: CFG way pnm
    > Sets which input/output port is accessible."""
    if len(contents) != 3:
        return mkerror(lenerror, "incorrect amount of arguments")
    else:
        cfgIO = contents[1]
        cfgNum = contents[2]

        match cfgIO:
            case "inp":
                cfgIO = "1"
            case "out":
                cfgIO = "0"
            case _:
                cfgIO = "N/A"

        try:
            if int(cfgNum) > 7 or int(cfgNum) < 0:
                cfgNum = "N/A,val"
            else:
                cfgNum = exactbit(cfgNum, 3)
        except ValueError:
            cfgNum = "N/A,err"

        if cfgIO == "N/A":
            return mkerror(argerror, "port way unrecognizable")
        elif cfgNum == "N/A,err":
            return mkerror(argerror, "port number unrecognizable")
        elif cfgNum == "N/A,val":
            return mkerror(valerror, "port number out of range")
        else:
            return "1001"+cfgIO+cfgNum+24*"0"

def InstEnd(contents):
    """'END' - End/Process halt instruction | Opcode '1111'\n
    Syntax: END (excode)
    > Halts the further continuation of the process.\n
    > If exit code is supplied, displays the code when activated. If not supplied (by default), it will display 0."""
    if len(contents) == 1:
        return "1111"+28*"0"
    elif len(contents) == 2:
        endCode = convbases(contents[1])
        if endCode == "N/A,def" or endCode == "N/A,base":
            return mkerror(argerror, "exit code value unrecognizable")
        elif endCode == "N/A,digit":
            return mkerror(argerror, "exit code value incorrectly defined in its base")
        elif int(endCode) > 65535:
            return mkerror(valerror, "exit code value out of range")
        else:
            return "1111"+exactbit(endCode, 16)+12*"0"
    else:
        return mkerror(lenerror, "incorrect amount of arguments")

# File setup

rawFile = open("raw.txt", "r")
rawLine = rawFile.readline()

encodedFile = open("encoded.txt", "w")

lineNo = 0

# Main loop

while rawLine:

    # Instruction read preparations

    mnemonic = rawLine.strip()
    comment = mnemonic.find("#")    # comment deletion
    if comment == 0:
        mnemonic = ""
    elif comment != -1:
        mnemonic = mnemonic[0:comment]

    contents = mnemonic.split()
    try:
        inst = contents[0]
    except IndexError:
        inst = ""

    # Instruction matching and decoding

    match inst:
        case "MOV":
            code = InstMov(contents)
        case "ART":
            code = InstArt(contents)
        case "LGC":
            code = InstLgc(contents)
        case "JMP":
            code = InstJmp(contents)
        case "IDC":
            code = InstIdc(contents)
        case "CAP":
            code = InstCap(contents)
        case "SHF":
            code = InstShf(contents)
        case "MEM":
            code = InstMem(contents)
        case "DSP":
            code = InstDsp(contents)
        case "CFG":
            code = InstCfg(contents)
        case "END":
            code = InstEnd(contents)
        case "":
            code = ""
        case _:
            code = mkerror(inserror, "instruction opcode is unrecognizable")

    # Empty, errored and successful line encoding and resolving

    if code == "N/A":
        errorList.append(lineNo+1)
    elif code == "":
        encodedFile.write("")
    else:
        full = hex(int(code, 2))[2:]
        full = "0"*(8-len(full))+full
        encodedFile.write(full+"\n")

    lineNo += 1
    rawLine = rawFile.readline()

rawFile.close()
encodedFile.close()

# Final output, result

if len(errorList) > 0:
    print(f"[WARN] Error(s) ocurred in {len(errorList)} line(s): {errorList}")
    print("[WARN] List of error(s):")
    for err in errors:
        print(err, end="")
    encodedFile = open("encoded.txt", "w")
    encodedFile.write("Error(s) have been found in the original code! Fix them first, then run again.\n")
    encodedFile.write("List of error(s):\n")
    for err in errors:
        encodedFile.write("Line #"+err)
    encodedFile.close()
else:
    print(f"Assembly completed flawlessly: {lineNo} line(s), {(lineNo)*4} byte(s)")