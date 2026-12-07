# ASSEMBLER FOR CUSTOM 16 BIT CPU (COBALT-16) ASSEMBLY LANGUAGE 
#
# MOV ART LGC JMP IDC CAP SHF MEM DSP END

inserror = " [ERROR] Incorrect instruction: opCodeError "                  #opcode is not recognized
lenerror = " [ERROR] Incorrect instruction: lengthError "                  #the length of the line itself falls out of a possible instruction boundary
stxerror = " [ERROR] Incorrect instruction: syntaxError "                  #wrong syntax is used for the current configuration
argerror = " [ERROR] Incorrect instruction argument(s): argumentError "    #general argument is incorrectly given
regerror = " [ERROR] Incorrect instruction argument(s): registerError "    #the register argument is not recognized
valerror = " [ERROR] Incorrect instruction argument(s): valueError "       #the value given in the argument reaches beyond its bitlimit

errorList = []
errors = []

def register(reg):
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
    val = int(val)
    val = bin(val)[2:len(bin(val))]
    val = (bits-len(val))*"0"+str(val)
    return val

def convbases(value):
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
    errors.append(str(lineNo+1)+errorstr+"- "+message+"\n")
    return "N/A"

def twoscomp(value, bits):
    if int(value) >= 0 or str(value).isdecimal():
        return value
    else:
        fval = 2**(int(bits)-1) # -1 = 15 (1111) because -8 +7; -2 = 14 (1110) because -8 +6 | x = value+fval, return x+fval
        return int(value)+2*fval


rawFile = open("raw.txt", "r")
rawLine = rawFile.readline()

encodedFile = open("encoded.txt", "w")

lineNo = 0

while rawLine:

    mnemonic = rawLine.strip()
    comment = mnemonic.find("#")    #comment deletion
    if comment == 0:
        mnemonic = ""
    elif comment != -1:
        mnemonic = mnemonic[0:comment-1]

    line = mnemonic
    length = len(line)
    contents = line.split()
    try:
        inst = contents[0]
    except IndexError:
        inst = ""

    if inst == "MOV":       #move instruction: 0, 0000                      MOV rg1 rg2; MOV rg1 val; REFACTOR V2 COMPLETE
        if len(contents) != 3:
            code = mkerror(lenerror, "incorrect amount of arguments")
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
                code = mkerror(argerror, "second argument unrecognizable")
            elif movDest == "N/A":
                code = mkerror(regerror, "destination register unrecognizable")
            elif movSta == "N/A,digit":
                code = mkerror(valerror, "value incorrectly defined")
            elif str(movSta)[0] == "R": # if MOV A. (start -> dest)
                code = "0000"+"0"+movDest[1:5]+movSta[1:5]+19*"0"
            elif int(movSta) > 65535 or int(movSta) < -32768:
                code = mkerror(valerror, "value defined is out of bounds")
            else: # if MOV B. (value -> dest)
                movSta = exactbit(twoscomp(movSta, 16), 16)
                code = "0000"+"1"+movDest[1:5]+movSta+7*"0"

    elif inst == "ART":     #arithmetic instruction: 1, 0001                ART mth rg1 rg2; REFACTOR V2 COMPLETE
        if len(contents) != 4:
            code = mkerror(lenerror, "incorrect amount of arguments")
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
                code = mkerror(argerror, "arithmetic operation unrecognizable")
            elif artDest == "N/A" or artDest[0] != "R":
                code = mkerror(regerror, "main operand register unrecognizable")
            elif artOp == "N/A" or artOp[0] != "R":
                code = mkerror(regerror, "secondary operand register unrecognizable")
            else:
                code = "0001"+artIns+artDest[1:]+artOp[1:]+"0"*18

    elif inst == "LGC":     #logic instruction: 2, 0010                     LGC lgc rg1 rg2; LGC not reg; REFACTOR V2 COMPLETE
        if len(contents) != 4 and len(contents) != 3:
            code = mkerror(lenerror, "incorrect amount of arguments")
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
                    code = mkerror(stxerror, "'LGC not' syntax does not require secondary operand register")
                elif lgcDest == "N/A" or lgcDest[0] != "R":
                    code = mkerror(regerror, "main operand register unrecognizable")
                else:
                    code = "0010"+lgcIns+lgcDest[1:]+22*"0"
            elif lgcIns == "00" or lgcIns == "01" or lgcIns == "10":
                if lgcOp == "N/A,omit":
                    code = mkerror(stxerror, "'LGC and/or/xor' syntax requires secondary operand register")
                else:
                    lgcOp = register(lgcOp)
                    if lgcDest == "N/A" or lgcDest[0] != "R":
                        code = mkerror(regerror, "main operand register unrecognizable")
                    elif lgcOp == "N/A" or lgcOp[0] != "R":
                        code = mkerror(regerror, "secondary operand register unrecognizable")
                    else:
                        code = "0010"+lgcIns+lgcDest[1:]+lgcOp[1:]+18*"0"
            else:
                code = mkerror(argerror, "logic operation unrecognizable")          

    elif inst == "JMP":     #process branch (jump) instruction: 3, 0011     JMP i cnd rg1 rg2; REFACTOR V2 COMPLETE
        if len(contents) != 3 and len(contents) != 5:
            code = mkerror(lenerror, "incorrect amount of arguments")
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
                code = mkerror(argerror, "line address unrecognizable")
            elif jmpCnd == "N/A":
                code = mkerror(argerror, "jump condition unrecognizable")
            elif jmpAddr == "N/A,val":
                code = mkerror(valerror, "line address out of bounds")
            elif jmpCnd == "N/A,imdstx":
                code = mkerror(stxerror, "immediate 'JMP' instruction does not require any registers")
            elif jmpCnd == "N/A,stx":
                code = mkerror(stxerror, "non-immediate 'JMP' instruction requires 2 registers")
            elif jmpRg1 == "N/A" or convbases(jmpRg1)[0:3] != "N/A":
                code = mkerror(regerror, "first comparable register unrecognizable")
            elif jmpRg2 == "N/A" or convbases(jmpRg2)[0:3] != "N/A":
                code = mkerror(regerror, "second comparable register unrecognizable")
            else:
                code = "0011"+jmpAddr+jmpCnd+jmpRg1[1:]+jmpRg2[1:]

    elif inst == "IDC":     #in/decrement instruction: 4, 0100              IDC dir reg; REFACTOR V2 COMPLETE
        if len(contents) != 3:
            code = mkerror(lenerror, "incorrect amount of arguments")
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
                code = mkerror(argerror, "in/decrement direction unrecognizable")
            elif idcReg == "N/A" or idcReg[0] != "R":
                code = mkerror(regerror, "register unrecognizable")
            else:
                code = "0100"+idcDir+idcReg[1:]+23*"0"

    elif inst == "CAP":     #bitcapping instruction: 5, 0101                CAP reg b ln; REFACTOR V2 COMPLETE
        if len(contents) != 4:
            code = mkerror(lenerror, "incorrect amount of arguments")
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
                code = mkerror(regerror, "register unrecognizable")
            elif capBgn == "N/A,base":
                code = mkerror(argerror, "bitcap beginning bit unrecognizable")
            elif capBgn == "N/A,val":
                code = mkerror(valerror, "bitcap beginning bit out of range")
            elif capLen == "N/A,base":
                code = mkerror(argerror, "bitcap length unrecognizable")
            elif capLen == "N/A,val":
                code = mkerror(valerror, "bitcap length out of range")
            else:
                code = "0101"+capReg[1:]+capBgn+capLen+16*"0"

    elif inst == "SHF":     #bitshifting instruction: 6, 0110               SHF reg dir val
        if length < 13 or length > 14:
            errors.append(str(lineNo+1)+lenerror+"\n")
            code = "N/A"
        else:
            shfReg = register(line[4:7])
            shfDir = line[8:11]
            shfVal = line[12:length]

            if shfReg == "N/A" or str.isdecimal(shfReg):
                errors.append(str(lineNo+1)+regerror+"\n")
                code = "N/A"
            elif shfDir != "dwn" and shfDir != "_up":
                errors.append(str(lineNo+1)+argerror+"\n")
                code = "N/A"
            elif int(shfVal) > 15:
                errors.append(str(lineNo+1)+valerror+"\n")
                code = "N/A"
            else:
                shfVal = exactbit(shfVal, 4)

                if shfDir == "dwn":
                    code = "0110"+shfReg[1:5]+"0"+shfVal+"0000000000000000000"
                elif shfDir == "_up":
                    code = "0110"+shfReg[1:5]+"1"+shfVal+"0000000000000000000"
                else:
                    code = "N/A"
                    errors.append(str(lineNo+1)+argerror+"\n")

    elif inst == "MEM":     #memory access instruction: 7, 0111             MEM p+ins rg1 rg2; MEM DMP adr val; REFACTOR V2 COMPLETE
        if len(contents) != 4:
            code = mkerror(lenerror, "incorrect amount of arguments")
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
                code = mkerror(argerror, "invalid address length")
            elif dmpAddr == "N/A,err":
                code = mkerror(argerror, "address unrecognizable")
            elif dmpAddr == "N/A,val":
                code = mkerror(valerror, "address value out of bounds")
            elif dmpVal == "N/A,digit":
                code = mkerror(argerror, "dump value incorrectly defined within its base")
            elif dmpVal == "N/A,def" or dmpVal == "N/A,base":
                code = mkerror(argerror, "dump value unrecognizable")
            else:
                dmpVal = exactbit(dmpVal, 16)
                code = "0111"+dmpAddr+dmpVal+"1"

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
                code = mkerror(argerror, "memory partition unrecognizable")
            elif memIns == "N/A":
                code = mkerror(argerror, "memory command unrecognizable")
            elif memRg1 == "N/A" or memRg1[0] != "R":
                code = mkerror(regerror, "value register unrecognizable")
            elif memRg2 == "N/A" or memRg2[0] != "R":
                code = mkerror(regerror, "address register unrecognizable")
            else:
                code = "0111"+memPlc+memIns+memRg1[1:]+memRg2[1:]+17*"0"+"1"


        """if length != 15 and line[4:7] != "dmp":
            errors.append(str(lineNo+1)+lenerror+"\n")
            code = "N/A"
        elif length < 13 and line[4:7] == "dmp":
            errors.append(str(lineNo+1)+lenerror+"\n")
            code = "N/A"
        else:
            if line[4:7] == "dmp":      #memory dump
                dmpAddr = line[8:11]
                dmpVal = line[12:length]

                dmpAddrVal = 0

                for i in range(3):
                    if hex2dec(dmpAddr[-i-1]) == "N/A":
                        dmpAddrVal = "N/A"
                        break
                    else:
                        dmpAddrVal += (16**i)*int(dmpAddr[-i-1], 16)
                dmpAddr = dmpAddrVal

                dmpValEx = 0

                if dmpVal[0:2] == "0b": #if given value is binary
                    for i in range(len(dmpVal[2:len(dmpVal)])):
                        if int(dmpVal[-(i+1)]) != 0 and int(dmpVal[-(i+1)]) != 1: #incorrect digit
                            dmpValEx = "N/A"
                            break
                        else:
                            bit = int(dmpVal[-(i+1)])*(2**i)
                            dmpValEx += bit
                    dmpVal = dmpValEx
                elif dmpVal[0:2] == "0x": #if given value is hexadecimal
                    for i in range(len(dmpVal[2:len(dmpVal)])):
                        if hex2dec(dmpVal[-(i+1)]) == "N/A": #incorrect digit
                            dmpValEx = "N/A"
                            break
                        else:
                            hexa = int(hex2dec(dmpVal[-(i+1)]))*(16**i)
                            dmpValEx += hexa
                    dmpVal = dmpValEx
                elif str.isdecimal(dmpVal) == False: #if given value cannot be recognized as hex, bin or decimal
                    dmpVal = "N/A"

                if dmpAddr == "N/A" or dmpVal == "N/A": #error checks
                    errors.append(str(lineNo+1)+argerror+"\n")
                    code = "N/A"
                elif int(dmpAddr) > 2047 or int(dmpVal) > 65535:
                    errors.append(str(lineNo+1)+valerror+"\n")
                    code = "N/A"
                else:
                    dmpVal = exactbit(dmpVal, 16)

                    dmpAddr = exactbit(dmpAddr, 11)

                    code = "0111"+dmpAddr+dmpVal+"1"

            elif line[4:7] == "dre" or line[4:7] == "dst" or line[4:7] == "ere" or line[4:7] == "est":
                memPlc = line[4]
                memIns = line[5:7]

                if memPlc == "d":
                    memPlc = "0"
                elif memPlc == "e":
                    memPlc = "1"

                if memIns == "re":
                    memIns = "0"
                elif memIns == "st":
                    memIns = "1"

                memOp = register(line[8:11])
                memAddr = register(line[12:15])

                if memOp == "N/A" or memAddr == "N/A" or str.isdecimal(memOp) or str.isdecimal(memAddr):
                    errors.append(str(lineNo+1)+regerror+"\n")
                    code = "N/A"
                else:
                    code = "0111"+memPlc+memIns+memOp[1:5]+memAddr[1:5]+"000000000000000000"
            else:
                errors.append(str(lineNo+1)+argerror+"\n")
                code = "N/A"""

    elif inst == "DSP":     #display access instruction: 8, 1000            DSP i/o reg; REFACTOR V2 COMPLETE
        if len(contents) != 3 and len(contents) != 4:
            code = mkerror(lenerror, "incorrect amount of arguments")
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
                code = mkerror(argerror, "dataflow way unrecognizable")
            elif dspReg == "N/A" or dspReg[0] != "R":
                code = mkerror(regerror, "address register unrecognizable")
            elif dspImd == "N/A,arg":
                code = mkerror(argerror, "immediate argument unrecognizable")
            else:
                code = "1000"+dspIO+dspReg[1:]+dspImd+(22*"0")

    elif inst == "END":     #process halt instruction: F, 1111              END (exc)
        exCode = line[4:length]
        if len(exCode) == 0:
            code = "1111"+28*"0"
        elif str.isdecimal(exCode) == False:
            errors.append(str(lineNo+1)+argerror+"\n")
            code = "N/A"
        elif len(exCode) != 0 and int(exCode) < 65536:
            exCode = exactbit(exCode, 16)
            code = "1111"+str(exCode)+"000000000000"
        elif len(exCode) != 0 and int(exCode) > 65535:
            errors.append(str(lineNo+1)+valerror+"\n")
            code = "N/A"
    
    elif inst == "":
        code = ""
    
    else:
        code = mkerror(inserror, "instruction opcode is unrecognizable")

    if code == "N/A":
        errorList.append(lineNo+1)
    elif code == "":
        encodedFile.write("")
    else:
        full = ""
        for i in range(8):
            curr = code[i*4:(i+1)*4]
            curr = hex(int(curr, 2))
            curr = curr[2:len(curr)]
            full += curr
        encodedFile.write(full+"\n")


    lineNo += 1
    rawLine = rawFile.readline()

rawFile.close()
encodedFile.close()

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