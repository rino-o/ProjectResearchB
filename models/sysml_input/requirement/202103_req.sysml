package Requirements {
	import Definitions::PartDefinitions::*;
	import VehicleConfiguration_b::*;
	import VehicleConfiguration_b::PartsTree::*;
	import vehicle_b_SpecificationContext::*;
	item marketSurvey;
	dependency from vehicleSpecification to marketSurvey;
	part vehicle_b_SpecificationContext {
		// The subject of the specification is vehicle:Vehicle, which is a
		// usage of the black box specification. Other vehicles are further
		// specializations of this black box specification.
		// Redefine vehicle_b within the vehicle_b_Specification Context so
		// satisfies can be added.
		part redefines vehicle_b;
		requirement vehicleSpecification {
			subject vehicle: Vehicle;
			requirement id '1' vehicleMassRequirement: MassRequirement {
				doc /* The total mass of a vehicle shall be less than or equal
					* to the required mass.*/
				/* Assume total mass includes a full tank of gas*/
				attribute redefines massRequired = 2000;
				attribute redefines massActual = vehicle::mass;
			}
			requirement id '2' vehicleFuelEconomyRequirements {
				doc /* fuel economy requirements group */
				attribute assumedCargoMass :> ISQ::mass;
				requirement id '2_1' cityFuelEconomyRequirement: FuelEconomyRequirement {
					redefines requiredFuelEconomy = 25; //@[mpg];
					assume constraint {
						assumedCargoMass >= 500 @[kg]
					}
				}
				requirement id ' 2_2' highwayFuelEconomyRequirement: FuelEconomyRequirement {
					redefines requiredFuelEconomy = 30; //@[mpg]
					attribute assumedCargoMass :> ISQ::mass;
					assume constraint {
						assumedCargoMass >= 500 @[kg]
					}
				}
			}
		}
		satisfy vehicleSpecification::vehicleMassRequirement by vehicle_b;
		satisfy vehicleSpecification::vehicleFuelEconomyRequirements by vehicle_b;
		//this should not pass the requirement since vehicle_b::mass=2010
		//and the massRequired=2000
		requirement engineSpecification {
			doc /* Engine power requirements group */
			subject engine: Engine;
			requirement torqueGeneration: TorqueGenerationRequirement;
			requirement drivePowerInterface: DrivePowerInterfaceRequirement;
		}
		satisfy engineSpecification::torqueGeneration by vehicle_b::engine;
	}
}