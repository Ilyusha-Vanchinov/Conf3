; Пример 3: вектор [10, 20, 30, 40, 50, 60], вычитаемое 25.
; Результат в 300..305: [-15, -5, 5, 15, 25, 35].

load_const 25
load_const 200
store_mem 0

load_const 10
load_const 100
store_mem 0

load_const 20
load_const 101
store_mem 0

load_const 30
load_const 102
store_mem 0

load_const 40
load_const 103
store_mem 0

load_const 50
load_const 104
store_mem 0

load_const 60
load_const 105
store_mem 0

load_mem 100
sub_mem 200
load_const 300
store_mem 0

load_mem 101
sub_mem 200
load_const 301
store_mem 0

load_mem 102
sub_mem 200
load_const 302
store_mem 0

load_mem 103
sub_mem 200
load_const 303
store_mem 0

load_mem 104
sub_mem 200
load_const 304
store_mem 0

load_mem 105
sub_mem 200
load_const 305
store_mem 0