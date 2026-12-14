def rome_to_arab(s):
    roman_dict = {'I': 1, 'V': 5, 'X': 10, 'L': 50, 'C': 100, 'D': 500, 'M': 1000}
    
    num = []
    current = ''
    for char in s:
        if char == '!':
            num.append(current)
            current = ''
        else: current += char
    if current: num.append(current) # для последнего числа
    
    def convert_rome(rome):
        total = 0
        for char in reversed(rome): total += roman_dict[char]
        return total
    
    result = []
    for n in num: result.append(convert_rome(n))
    
    return result

s = "XIII!II!MC"
print(rome_to_arab(s))
