data = []
while True:
    opros = input('Введите результаты опроса: ').strip()
    if opros == 'Stop': break
    data.append(int(opros))

avg = sum(data) / len(data)

data_s = sorted(data)
if len(data_s) % 2 == 0: median = data_s[len(data_s) // 2]
else: median = (data_s[len(data_s) // 2] + data_s[len(data_s) // 2 - 1]) / 2

freq_data = {}
for x in data:
    if x in freq_data: freq_data[x] += 1
    else: freq_data[x] = 1
max_freq = 0
min_freq = None
for key, cnt in freq_data.items():
    if cnt > max_freq: max_freq = cnt
    if min_freq is None or cnt < min_freq: min_freq = cnt
if max_freq == min_freq: print('Моды нет')
else:
    modes = []
    for value, cnt in freq_data.items():
        if cnt == max_freq: modes.append(str(value))
    print("Мода:",  ' '.join(modes))

print(f'Медиана: {median}')
print(f'Среднее: {avg}')
