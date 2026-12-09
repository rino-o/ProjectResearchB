package VerticalTest {

    // R1：抽象の要求
    requirement def StopReq { doc /* 止まれること */ }
    requirement stopReq : StopReq;

    // R2：具体の要求
    requirement def BrakeDistanceReq { doc /* 時速100kmから40m以内で止まる */ }
    requirement brakeDistanceReq : BrakeDistanceReq;

    // 垂直（要求）：R2 は R1 を詳細化する（書き方A：正式名に # を付ける）
    #ModelingMetadata::Refinement dependency brakeDistanceReq to stopReq;

    // A1：抽象のブロック
    part def Brake;
    part brake : Brake;

    // A2：具体のブロック
    part def HydraulicBrake;
    part hydraulicBrake : HydraulicBrake;

    // 垂直（ブロック）：A2 は A1 を詳細化する（要求と同じ書き方A。使用どうしに貼る）
    #ModelingMetadata::Refinement dependency hydraulicBrake to brake;

    // 水平：要求 ↔ ブロック
    satisfy stopReq by brake;
    satisfy brakeDistanceReq by hydraulicBrake;
}
