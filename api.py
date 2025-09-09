from livekit.agents import llm
import enum
from typing import Annotated
import logging
from db_driver import DatabaseDriver

logger = logging.getLogger("user-data")
logger.setLevel(logging.INFO)

DB = DatabaseDriver()

class CarDettails(enum.Enum):
    VIN = "vin"
    MAKE = "make"
    MODEL = "model"
    YEAR = "year"


class AssistantFnc(llm.FunctionContext):
    def __init__(self):
        super().__init__()
        self.name = "assistant_function"
        self.description = "A function to assist users with their queries using multimodal capabilities."

        self._car_detail = {       
            CarDettails.VIN.value: self.get_car_by_vin,
            CarDettails.MAKE.value: self.get_car_by_make,
            CarDettails.MODEL.value: self.get_car_by_model,
            CarDettails.YEAR.value: self.get_car_by_year,
        }

    @llm.ai.callable(description="Get car details by VIN")
    def lookup_car(self, vin: Annotated[ str, llm.TypeInfo(description="The vin of the car to lookup")]):
        logger.info("Looking up car with VIN: %s", vin)

        result = DB.get_car_by_vin(vin)
        if result is None:
            return f"No car found with VIN: {vin}"
        
        ## otherwise set context
        self._car_detail ={
            CarDettails.VIN: result.vin,
            CarDettails.MAKE: result.make,
            CarDettails.MODEL: result.model,
            CarDettails.YEAR: result.year,
        }

        car_str = ""
        for key, value in self._car_detail.items():
            car_str += f"{key.capitalize()}: {value}\n"

        return f"The car details are as follows:\n{car_str}"
    
    @llm.ai_callable(description="get the details of the current car")
    def get_car_details(self):
        logger.info("get car  details")
        return f"The car details are: {self.get_car_str()}"
    
    
@llm.ai.callable(description="Create a new car")
def create_car(self, 
               vin: Annotated[ str, llm.TypeInfo(description="The vin of the car to create")],
               make: Annotated[ str, llm.TypeInfo(description="The make of the car to create")],
               model: Annotated[ str, llm.TypeInfo(description="The model of the car to create")],
               year: Annotated[ int, llm.TypeInfo(description="The year of the car to create")]):

    logger.info("Creating car - vin: %s make: %s model: %s year: %d", vin, make, model, year)

    result = DB.create_car(vin, make, model, year)
    if result is None:
        return f"Failed to create car"

    self._car_detail = {
            CarDettails.VIN: result.vin,
            CarDettails.MAKE: result.make,
            CarDettails.MODEL: result.model,
            CarDettails.YEAR: result.year,
    }

    return "Car created."

def has_car(self):
        return self._car_detail[CarDettails.VIN] != ""
