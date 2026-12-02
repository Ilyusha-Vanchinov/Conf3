; Тестовая задача: поэлементное вычитание 163 из вектора длины 6.
; Исходный вектор: [500, 400, 300, 200, 100, 50]
; Результат должен быть в адресах 300..305.

; 1. Вычитаемое 163 в память по адресу 200
load_const 163
load_const 200
store_mem 0

; 2. Исходный вектор в память 100..105
load_const 500
load_const 100
store_mem 0

load_const 400
load_const 101
store_mem 0

load_const 300
load_const 102
store_mem 0

load_const 200
load_const 103
store_mem 0

load_const 100
load_const 104
store_mem 0

load_const 50
load_const 105
store_mem 0

; 3. Поэлементное вычитание, результат в 300..305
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