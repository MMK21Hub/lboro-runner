from enum import Enum


class Place:
    class WavyTop(Enum):
        LOBBY = "Lobby"
        LOBBY_HALFWAY_UPSTAIRS = "Lobby, halfway up stairs"
        FACING_MAIN_DOORS = "Facing main doors"
        STUDY_ROOMS_NR_MAIN_ENTRANCE = "Study rooms near main entrance"
        NORTH_CORRIDOR = "North corridor"
        SOUTH_CORRIDOR_1 = "South corridor, section 1"
        SOUTH_CORRIDOR_2 = "South corridor, section 2"
        SMALL_STUDY_ROOMS = "Small study rooms"
        KITCHEN = "Kitchen"
        COMPUTER_LAB_AREA = "Computer lab area"
        COMPUTER_LAB = "Computer lab"
        SOUTH_EXIT = "South exit"
        LOCKED_CLASSROOMS_OPP_COMPUTER_LAB = "Locked classrooms, opposite computer lab"
        BASEMENT_STAIRS_1 = "Basement stairs 1"
        BASEMENT_STAIRS_2 = "Basement stairs 2"
        BASEMENT = "Wavy Top basement"
        NUCLEAR_AREA_STAIRS = "Nuclear area stairs"
        LOCKED_CLASSROOMS_NORTH = "Locked classrooms, near nuclear room"
        NUCLEAR_TESTING_ROOM = "Nuclear testing room"
        BOTTOM_OF_BROCKINGTON_STAIRS = "Bottom of Brockington stairs"
        UP_MORE_STAIRS = "Up more stairs"
        SOME_LOCKED_CLASSROOMS = "Some locked classrooms"
        TO_BROCKINGTON = "To Brockington"


type AnyPlace = Place.WavyTop


# Cardinal directions
class Cardinal(Enum):
    NORTH = 0
    EAST = 90
    SOUTH = 180
    WEST = 270


N, S, E, W = Cardinal.NORTH, Cardinal.SOUTH, Cardinal.EAST, Cardinal.WEST

type Destinations = dict[Cardinal, AnyPlace]
type BuildingMap = dict[AnyPlace, Destinations]
type Map = dict[type[AnyPlace], BuildingMap]

MAP: Map = {
    Place.WavyTop: {
        Place.WavyTop.LOBBY: {
            W: Place.WavyTop.LOBBY_HALFWAY_UPSTAIRS,
            E: Place.WavyTop.FACING_MAIN_DOORS,
            S: Place.WavyTop.STUDY_ROOMS_NR_MAIN_ENTRANCE,
            # N: Place.WavyTop.NORTH_CORRIDOR,
            # TODO: this section of the building isn't done yet
        },
        Place.WavyTop.LOBBY_HALFWAY_UPSTAIRS: {
            E: Place.WavyTop.LOBBY,
            S: Place.WavyTop.SOUTH_CORRIDOR_1,
            # N: Place.WavyTop.BOTTOM_OF_BROCKINGTON_STAIRS,
            # TODO: this section isn't done yet either
        },
        Place.WavyTop.FACING_MAIN_DOORS: {
            W: Place.WavyTop.LOBBY,
        },
        Place.WavyTop.STUDY_ROOMS_NR_MAIN_ENTRANCE: {
            N: Place.WavyTop.LOBBY,
        },
        Place.WavyTop.NORTH_CORRIDOR: {
            S: Place.WavyTop.LOBBY,
            W: Place.WavyTop.NUCLEAR_AREA_STAIRS,
        },
        Place.WavyTop.SOUTH_CORRIDOR_1: {
            N: Place.WavyTop.LOBBY_HALFWAY_UPSTAIRS,
            S: Place.WavyTop.SOUTH_CORRIDOR_2,
            W: Place.WavyTop.SMALL_STUDY_ROOMS,
        },
        Place.WavyTop.SOUTH_CORRIDOR_2: {
            N: Place.WavyTop.SOUTH_CORRIDOR_1,
            W: Place.WavyTop.KITCHEN,
            S: Place.WavyTop.COMPUTER_LAB_AREA,
            E: Place.WavyTop.BASEMENT_STAIRS_1,
        },
        Place.WavyTop.SMALL_STUDY_ROOMS: {
            E: Place.WavyTop.SOUTH_CORRIDOR_1,
        },
        Place.WavyTop.KITCHEN: {
            E: Place.WavyTop.SOUTH_CORRIDOR_2,
        },
        Place.WavyTop.COMPUTER_LAB_AREA: {
            N: Place.WavyTop.SOUTH_CORRIDOR_2,
            W: Place.WavyTop.COMPUTER_LAB,
            S: Place.WavyTop.SOUTH_EXIT,
        },
        Place.WavyTop.COMPUTER_LAB: {
            E: Place.WavyTop.COMPUTER_LAB_AREA,
        },
        Place.WavyTop.SOUTH_EXIT: {
            N: Place.WavyTop.COMPUTER_LAB_AREA,
        },
        Place.WavyTop.BASEMENT_STAIRS_1: {
            W: Place.WavyTop.SOUTH_CORRIDOR_2,
            E: Place.WavyTop.BASEMENT_STAIRS_2,
        },
        Place.WavyTop.BASEMENT_STAIRS_2: {
            W: Place.WavyTop.BASEMENT_STAIRS_1,
            E: Place.WavyTop.BASEMENT,
        },
        Place.WavyTop.BASEMENT: {
            W: Place.WavyTop.BASEMENT_STAIRS_2,
        },
        Place.WavyTop.NUCLEAR_AREA_STAIRS: {
            E: Place.WavyTop.NORTH_CORRIDOR,
        },
        Place.WavyTop.BOTTOM_OF_BROCKINGTON_STAIRS: {
            S: Place.WavyTop.LOBBY_HALFWAY_UPSTAIRS,
            E: Place.WavyTop.UP_MORE_STAIRS,
        },
        Place.WavyTop.UP_MORE_STAIRS: {
            W: Place.WavyTop.BOTTOM_OF_BROCKINGTON_STAIRS,
            N: Place.WavyTop.TO_BROCKINGTON,
        },
        Place.WavyTop.TO_BROCKINGTON: {
            S: Place.WavyTop.UP_MORE_STAIRS,
        },
    }
}
