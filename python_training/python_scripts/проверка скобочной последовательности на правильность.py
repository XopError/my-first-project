def is_correct_brackets(text):
    balance = 0
    for char in text:
        if char == '(': balance += 1
        elif char == ')':
            balance -= 1
            if balance < 0:
                return False
        else: return False
    
    return balance == 0

print(is_correct_brackets("()"))           # True
print(is_correct_brackets("(()())"))     # True
print(is_correct_brackets(")("))          # False
print(is_correct_brackets("(()"))         # False
print(is_correct_brackets("())"))         # False
print(is_correct_brackets("((()))"))     # True
print(is_correct_brackets(""))              # True
