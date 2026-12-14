def min_edit_distance(word1, word2):
    """
    Вычисляет минимальное количество операций (вставка, удаление, замена),
    необходимых для преобразования word1 в word2.
    
    Требования:
    • Регистр не учитывается
    • Временная сложность: O(M*N)
    • Пространственная сложность: O(M*N)
    
    Аргументы:
        word1 (str): исходное слово (длина M)
        word2 (str): целевое слово (длина N)
        
    Возвращает:
        int: минимальное количество операций
    """
    # Приводим строки к нижнему регистру
    word1 = word1.lower()
    word2 = word2.lower()
    
    M, N = len(word1), len(word2)
    
    # Создаём матрицу размером (M+1) x (N+1)
    dp = [[0] * (N + 1) for _ in range(M + 1)]
    
    # Базовые случаи:
    # Преобразование пустой строки в word2[0:j] требует j вставок
    for j in range(N + 1):
        dp[0][j] = j
    
    # Преобразование word1[0:i] в пустую строку требует i удалений
    for i in range(M + 1):
        dp[i][0] = i
    
    # Заполняем матрицу
    for i in range(1, M + 1):
        for j in range(1, N + 1):
            if word1[i - 1] == word2[j - 1]:
                # Символы совпадают — операция не нужна
                dp[i][j] = dp[i - 1][j - 1]
            else:
                # Берём минимум из трёх возможных операций:
                # 1. Замена: dp[i-1][j-1] + 1
                # 2. Удаление: dp[i-1][j] + 1
                # 3. Вставка: dp[i][j-1] + 1
                dp[i][j] = 1 + min(
                    dp[i - 1][j - 1],  # замена
                    dp[i - 1][j],      # удаление
                    dp[i][j - 1]       # вставка
                )
    
    return dp[M][N]


# Демонстрация работы функции
if __name__ == "__main__":
    test_cases = [
        ("kitten", "sitting", 3),
        ("horse", "ros", 3),
        ("intention", "execution", 5),
        ("a", "a", 0),
        ("", "abc", 3),
        ("abc", "", 3),
        ("AbC", "aBc", 0),  # регистр не учитывается
        ("Python", "Java", 6),
    ]
    
    for w1, w2, expected in test_cases:
        result = min_edit_distance(w1, w2)
        status = "✓" if result == expected else "✗"
        print(f"{status} min_edit_distance('{w1}', '{w2}') = {result} (ожидалось {expected})")
