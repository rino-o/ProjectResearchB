package RefinementTest {
    private import ModelingMetadata::*;

    requirement def AbstractReq { doc /* 抽象の要求 */ }
    requirement def DetailedReq { doc /* 具体の要求 */ }

    // 書き方A：正式名に # を付けて、依存関係の前に書く
    requirement abstractA : AbstractReq;
    requirement detailedA : DetailedReq;
    #ModelingMetadata::Refinement dependency refineA from detailedA to abstractA;

    // 書き方B：依存関係の中に metadata として書く
    requirement abstractB : AbstractReq;
    requirement detailedB : DetailedReq;
    dependency refineB from detailedB to abstractB {
        metadata ModelingMetadata::Refinement;
    }

    // 書き方C：依存関係の中に @ で書く
    requirement abstractC : AbstractReq;
    requirement detailedC : DetailedReq;
    dependency refineC from detailedC to abstractC {
        @ModelingMetadata::Refinement;
    }
}
