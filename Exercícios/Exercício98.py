from time import sleep

def contador(ini, fi, pas):
  print(f'contador de {ini} até {fi} de {pas} até {pas}')
  if pas < 0:
    pas *= -1
  if pas == 0:
    pas= 1
  if ini < fi:
    cont= ini
    while cont <= fi:
      print(f'{cont} ', end='', flush=True)
      
      cont += pas
    print('FIM!')
  else:
    cont= ini
    while cont >= fi:
      print(f'{cont} ', end='', flush=True)
      
      cont-= pas
    print('FIM!')
contador(1, 10, 1)
contador(10, 0, 2)
print('agora é sua vez de personalisar \na contagem!')
inicio= int(input('digite um número inteiro \npara iniciar a contagem: '))
fim= int(input('digite um número inteiro \npara finalizar a contagem: '))
passo= int(input('digite um número \npara contar a contagem: '))
contador(inicio, fim, passo)