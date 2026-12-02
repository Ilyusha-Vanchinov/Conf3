; Вычитаемое 30 в память по адресу 500
load_const 30
load_const 500
store_mem 0

; 100 - 30 = 70 -> адрес 600
load_const 100
sub_mem 500
load_const 600
store_mem 0

; 250 - 30 = 220 -> адрес 601
load_const 250
sub_mem 500
load_const 601
store_mem 0

; 30 - 30 = 0 -> адрес 602
load_const 30
sub_mem 500
load_const 602
store_mem 0

; 1000 - 30 = 970 -> адрес 603
load_const 1000
sub_mem 500
load_const 603
store_mem 0