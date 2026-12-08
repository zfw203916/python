package main
import (
    "fmt"
)

//func main(){
    // 方式1：var + 显式类型
    //var name string = "ken"
    // 方式2：var + 类型推导
   // var age = 30
    // 方式3：短变量声明（只能在函数内部用）
    //score := 90
    //fmt.Println(name, age, score)

    //var i int
    //var s string
    //var b bool

    // const PI = 3.14159
    // const Name string = "Go"
    // const (
    //     A = 1
    //     B = 2
    // )

    // const (
    //     _ = iota
    //     StatusSuccess // 0
    //     StatusError          // 1
    //     StatusPending        // 2
    // )
    // fmt.Println(StatusSuccess, StatusError, StatusPending)
    // var r = '中'
    // fmt.Println(r)

    // var s string = "hello"
    // num := 10
    // var number float64 = 20.0
    // var b bool = true
    // fmt.Printf("s=%v, num=%v, number=%v, b=%v \n", s, num, number, b)
    // fmt.Printf("s type %T, num type %T, number tpye %T, b type %T \n", s,num, number, b)

    // const (
    //     Pending = iota
    //     Running
    //     Done
    //     Failed
    // )

    // var i int = 100
    // num := float64(i)
    // var number int32 = int32(i)
    // //fmt.Println(Pending, Running, Done, Failed)
    // fmt.Println(num, number)

    // var i int
    // var s string
    // var b bool
    // fmt.Printf("%v,%q,%v \n",i, s, b)

    // name := "ken"
    // var age int = 30
    // var score float32 = 92.5
    // fmt.Printf("我叫 %s，今年 %d 岁，成绩 %1.f 分 \n", name, age, score)

    //a, b := 10, 3
    // b := 3
    // fmt.Println(0 % float32(b))
    // age := 20
    // if age >= 10 {
    //     fmt.Println("you need understand something")
    // }

    // for i := 0; i < 3; i ++ {
    //     fmt.Println(i)
    // }
    // n := 0
    // for n < 3 {
    //     fmt.Println(n)
    //     n ++
    // }

    // n := 7
    // if n % 2 == 0 {
    //     fmt.Println("7是偶数")
    // } else {
    //     fmt.Println("7是奇数")
    // }
    
    // for i := 1; i <= 10; i++ {
    //     if i == 8 {
    //         break
    //     }
    //     if i % 2 == 0 {
    //         continue
    //     } 
        
    //    fmt.Println(i)
    // }
    // count :=0
    // for i := 1; i <= 100; i++ {
    //     count += i
    // }
    // fmt.Println(count)
    // score := 85
    // switch {
    //     case score >= 90:
    //         fmt.Println("优秀")
    //     case score >= 80:
    //         fmt.Println("良好")
    //     case score >= 60:
    //         fmt.Println("及格")
    //     default:
    //        fmt.Println("不及格") 
    // }
    // if n := 15; n % 3 == 0{
    //     fmt.Println(n)
    // }
    //  fmt.Println(n)
//}

// func add(a int, b int) int{
//     return a + b
// }
// func add2(a , b int) int{
//     return a + b
// }
// func divmod(a, b int) (int, int){
//     return a / b, a % b
// }

// func split(sum int) (x, y int){
//     x = sum * 4 / 9
//     y = sum - x
//     return 
// }

// func sum(nums ...int) int{
//     total := 0
//     for _, n := range nums{
//         total += n       
//     }
//     return total
// }

// func main(){
//     //fmt.Println(add(1,2), add2(4,5))
//    // fmt.Println(add2(3,4))
//    //q, _ := divmod(8, 4)
//    //q := divmod(8, 4)
//    //fmt.Println(q)
//    //fmt.Println(split(3))
//     fmt.Println(sum(1, 2, 3))       // 6
//     fmt.Println(sum())              // 0
//     fmt.Println(sum(1, 2, 3, 4, 5)) // 15

//     // 已有切片可以展开传入
//     nums := []int{10, 20, 30}
//     fmt.Println(sum(nums...))

// }

// func main(){
//     func(){
//         fmt.Println("hello")
//     }()
//     add := func(a, b int) int {
//         return a + b
//     }
//     fmt.Println(add(1,2))
// }

// func counter() func() int{
//     count := 0
//     return func() int{
//         count ++
//         return count
//     }
// }

// func main(){
//     c := counter()
//     fmt.Println(c()) // 1
//     fmt.Println(c()) // 2
//     fmt.Println(c()) // 3
    
//     c2 := counter()
//     fmt.Println(c2()) // 1，新的独立计数器
// }


// 简单实现，实际可用 math.Sqrt
// func sqrt(x float64)(float64, error){
//     if x < 0 {
//         return 0,fmt.Errorf("不能对负数 %g 开平方", x)
//     }
//     guess := x/2
//     for i := 0; i < 10; i++{
//         guess = (guess + x/guess) / 2
//     }
//     return guess , nil
// }
// func main(){
//     // defer fmt.Println("1")
//     // defer fmt.Println("2")
//     // defer fmt.Println("3")
//     // fmt.Println("main 结束")
//     //findUser(10)
//     for _, v := range[] float64{4, 9, -1} {
//         r, err := sqrt(v)
//         if err != nil {
//             fmt.Println("错误:", err)
//             continue
//         }
//         fmt.Println("sqrt(%g) = %4.f\n", v, r)
//     }

// }

// func divmod(a, b int) (int, int){
//     return a / b, a % b
// }
func divmod(a,  b int) (q,r int){
     q = a / b 
     r = a % b
    return
}
func main(){
    q,r := divmod(17, 5)
    fmt.Println(q,r)

}