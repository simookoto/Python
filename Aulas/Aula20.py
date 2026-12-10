def lin():
  print('============================')


#lin()
#print('                    GPS')
#lin()
def mensagem(msg):
  print('=='*10)
  print(msg)
  print('=='*10)


mensagem('C++ Python Javascript')
mensagem('Python é o melhor')

def mais(a, b):
  print(f'A= {a} e B= {b}')
  s= a+b
  print(f'a soma A + B = {s}')


mais(60, 7)

def cont(*núm):
  print(núm)


cont(3, 4, 6, 7)
cont(6, 9)
  