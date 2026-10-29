time=[]
jogador={}
partidas=[]

while True:
 jogador.clear()
 jogador['nome']= str(input('nome do jogador: '))
 parti= int(input(f'quantas partidas {jogador["nome"]} jogou?'))
 partidas.clear()

 for cont in range(0, parti):
  
   partidas.append(int(input(f'quantos gols na partida {cont+1}? ')))
   jogador['gols']= partidas[:]
   jogador['total']= sum(partidas)
   time.append(jogador.copy())
 
 while True:
   continu= str(input('quer continuar? [S/N]')).upper()[0]
   if continu in 'SN':
     break
   print('error! responda apenas Sim ou Não')
 if continu == 'N':
   break

print('=='*10)
print('cod ', end='')

for i in jogador.keys():
  print(f'{i:<15}', end='')
print()

print('=='*10)

for k, v in enumerate(time):

  print(f'{k:>4} ', end='')

  for din in v.values():
    
    print(f'{str(din):<15}', end='')
  print(' ')
print('=='*10)

while True:

  busca= int(input('digite o número do jogador \nque você quer ver os dados \n(999 para parar): '))

  if busca == 999:
    break

  if busca>= len(time):
    print(f'error! jogador do código {busca} não encontrado')
  else:

    print(f'--- levantamento do jogador {time[busca]["nome"]}:')

    for i, g in enumerate(time[busca]["gols"]):

      print(f'>>> no jogo {i} fez {g} gols.')
  print('=='*10)