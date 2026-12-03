package Vehicle {
    part def Vehicle {
        attribute mass : ScalarValues::Real;
        part engine : Engine;
        part wheels : Wheel[4];
        port fuelIn : FuelPort;
    }
    part def Engine {
        attribute power : ScalarValues::Real;
        port fuelIn : FuelPort;
    }
    part def Wheel {
        attribute diameter : ScalarValues::Real;
    }
    port def FuelPort;

    requirement def MassLimit {
        doc /* 車両質量は 2000 kg 以下であること */
        subject v : Vehicle;
    }

    part myCar : Vehicle;
}
