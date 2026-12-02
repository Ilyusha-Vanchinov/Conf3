; Пример 2: вектор [1, 0, 1, 0, 1, 0], вычитаемое 163.
; Результат в 300..305: [-162, -163, -162, -163, -162, -163].

load_const 163
load_const 200
store_mem 0

load_const 1
load_const 100
store_mem 0

load_const 0
load_const 101
store_mem 0

load_const 1
load_const 102
store_mem 0

load_const 0
load_const 103
store_mem 0

load_const 1
load_const 104
store_mem 0

load_const 0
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