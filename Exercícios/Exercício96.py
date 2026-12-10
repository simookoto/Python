def calc(largura, comprimento):
  area= largura * comprimento
  return(area)
  

print('=='*12)
print('       MEDIDOR DE TERRENO')
print('=='*12)
largura= float(input(f'largura: '))
comprimento= float(input(f'comprimento:'))

calculo= calc(largura, comprimento)

print(f'a area do terreno é {calculo}')