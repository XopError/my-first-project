from math import log
n=int(input())
total=-log(n)
for i in range(1,n+1):
    total+=(i**-1)
print(total)
