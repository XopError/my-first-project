def find_max_indices(matrix):

    if not matrix or not matrix[0]: return []

    max_val = max(max(row) for row in matrix)

    indices = []
    for i in range(len(matrix)):
        for j in range(len(matrix[i])):
            if matrix[i][j] == max_val:
                indices.append((i + 1, j + 1))
    
    return indices

n, m = map(int, input().split())
matrix = []
for _ in range(n):
    row = list(map(int, input().split()))
    matrix.append(row)

for idx in find_max_indices(matrix): print(idx[0], idx[1])

"""
Ввод:
3 4
1 2 3 4
5 6 7 8
9 8 7 9
Вывод:
3 1
3 4
"""
