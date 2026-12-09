package SatisfyTest {
    requirement def MaxSpeed { doc /* 最高速度は 180km/h 以上 */ }
    requirement maxSpeed : MaxSpeed;
    part def Engine;
    part engine : Engine;
    satisfy maxSpeed by engine;
}