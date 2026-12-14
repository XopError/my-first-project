n=int(input())
mx1=0
mx2=0
s=''
for i in range(n):
    k=int(input())
    if k>mx1:
        mx1,mx2=k,mx1
    if k<mx1 and mx2<k:
        mx2=k
print(mx1,mx2,sep='\n')
