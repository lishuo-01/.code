x = int(input('num:'))

a = x % 3
b = x % 5
c = x % 7

result = (70 * a + 21 * b + 15 * c) % 105

print('result=', result)