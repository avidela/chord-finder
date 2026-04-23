from dependency_injector import containers, providers

from implementations.chords import PyChordChordService
from implementations.formatters import TabStyleFormatter
from implementations.guitar import FretSpanFilter, StandardTuningFrettingService
from services import ChordService, FrettingService, PlayabilityFilter, TabFormatter


class Container(containers.DeclarativeContainer):
    """
    The dependency injection container for the application.
    """

    config = providers.Configuration()

    # --- Services ---

    # A singleton list of playability filters
    playability_filters: providers.Provider[list[PlayabilityFilter]] = providers.List(
        providers.Singleton(FretSpanFilter, max_span=config.playability.max_fret_span)
    )

    # A factory for the ChordService
    chord_service: providers.Provider[ChordService] = providers.Factory(
        PyChordChordService
    )

    # A singleton for the FrettingService, injecting the filters
    fretting_service: providers.Provider[FrettingService] = providers.Singleton(
        StandardTuningFrettingService, playability_filters=playability_filters
    )

    # A factory for the TabFormatter
    tab_formatter: providers.Provider[TabFormatter] = providers.Factory(
        TabStyleFormatter
    )
