pessoas= dict()
info= list()

soma= media= 0

while True:
  pessoas.clear()
  pessoas['nome']= str(input('Nome: '))
  pessoas['idade']= int(input('Idade: '))
  soma+= pessoas['idade']
  
  while True:
    pessoas['sexo']= str(input('Sexo [M/F]: ')).upper()[0]
  
    if pessoas['sexo'] in 'MF':
      break
  
    print('ERRO! digite apenas M ou F, \npor favor.')

  info.append(pessoas.copy())
  
  while True:
    continuar= str(input('Quer continuar? [S/N]')).upper()[0]
    if continuar in 'SN':
      break
  
    print(' ')
    print('ERRO! digite apenas S ou N, \npor favor.')

  if continuar == 'N':
    break

print('=='*10)
print(f'O número de pessoas cadastradas é {len(info)}')

media= soma / len(info)

print(f'A média de idades é {media:5.2f} anos.')
print(f'As mulheres cadastradas são: ', end='')

for pessoa in info:
  if pessoa['sexo']== 'F':

    print(f'{pessoa["nome"]} ', end=' ')
print(' ')
print(f'lista de pessoas \nque estão acima da média: ')

for pessoa in info:
  if pessoa['idade'] >= media:

    print('     ')

    for k, v in pessoa.items():

      print(f'{k} = {v}', end=' ')
    print()
print('<< ENCERRADO >>')