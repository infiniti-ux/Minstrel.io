# FUNGSI: Interpreter Brainfuck sederhana (offline).
# YANG HARUS KAMU LAKUKAN:
# 1. Tempel kode Brainfuck ke variabel CODE.
# 2. Jalankan: python3 brainfuck.py
CODE = "++++++++[>++++[>++>+++>+++>+<<<<-]>+>+>->>+[<]<-]>>.>---.+++++++..+++.>>.<-.<.+++.------.--------.>>+.>++."

tape = [0] * 30000
ptr = 0
pc = 0
out = []
brackets = {}
stack = []
for i, ch in enumerate(CODE):
    if ch == "[":
        stack.append(i)
    elif ch == "]":
        j = stack.pop()
        brackets[j] = i
        brackets[i] = j

while pc < len(CODE):
    c = CODE[pc]
    if c == ">": ptr += 1
    elif c == "<": ptr -= 1
    elif c == "+": tape[ptr] = (tape[ptr] + 1) & 0xFF
    elif c == "-": tape[ptr] = (tape[ptr] - 1) & 0xFF
    elif c == ".": out.append(chr(tape[ptr]))
    elif c == "[" and tape[ptr] == 0: pc = brackets[pc]
    elif c == "]" and tape[ptr] != 0: pc = brackets[pc]
    pc += 1
print("".join(out))
