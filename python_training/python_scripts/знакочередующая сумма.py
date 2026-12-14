x=int(input())
total=0
for i in range(x):
    if i%2==0:
        total+=i+1
    else:
        total-=i+1
print(total)
