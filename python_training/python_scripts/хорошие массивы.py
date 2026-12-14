def cnt_and_list_good_subarr(nums, k):

    n = len(nums)
    cnt = 0
    res = []

    for i in range(n):
        for j in range(i + 1, n + 1):
            sub_arr = nums[i:j]

            if sum(sub_arr) == k:
                cnt += 1
                res.append(sub_arr)

    return cnt, res

nums = [1,2,1,2,3]
k = 5
print(cnt_and_list_good_subarr(nums,k))
