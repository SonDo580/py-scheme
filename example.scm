;; 1. Variable definition
(define radius 10)
(define area (* pi (* radius radius)))
(print (quote circle-area:))
(print area)
(print)

;; 2. Conditional logic
(print (quote test-if:))
(if (> area 100) (print (quote large-circle)))
(if (< area 1) (print (quote tiny)) (print (quote not-tiny)))
(print)

;; 3. Recursive Procedure
(define factorial 
    (lambda (n) 
        (if (= n 0) 
            1
            (* n (factorial (- n 1))))))

(print (quote factorial-5:))
(print (factorial 5))
(print)

;; 4. Closures and set!
(define make-counter
    (lambda (n)
        (lambda ()
            (begin
                (set! n (+ n 1))
                n))))

(define count (make-counter 0))
(print (quote counter-step-1:))
(print (count))
(print (quote counter-step-2:))
(print (count))
(print)

;; 5. List processing
(define my-list (list 1 2 3 4))
(print (quote list-operations:))
(print (car my-list))
(print (cdr my-list))
(print (cons 0 my-list))
(print)

;; ... Other