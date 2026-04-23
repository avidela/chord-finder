from dependency_injector import containers, providers

from implementations.chords import PyChordChordService
from implementations.formatters import TabStyleFormatter
from implementations.guitar import FretSpanFilter, StandardTuningFrettingService
from implementations.voice_leading import StandardVoiceLeadingService
from implementations.voicing_characteristics import VoicingCharacteristicsCalculator
from implementations.voicing_selector import VoicingSelector
from implementations.chord_voicing_query_helper import ChordVoicingQueryHelper
from services import ChordService, FrettingService, PlayabilityFilter, TabFormatter, VoiceLeadingService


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

    # Providers for the new helper classes
    voicing_characteristics_calculator: providers.Provider[VoicingCharacteristicsCalculator] = providers.Factory(
        VoicingCharacteristicsCalculator
    )

    voicing_selector: providers.Provider[VoicingSelector] = providers.Factory(
        VoicingSelector,
        characteristics_calculator=voicing_characteristics_calculator
    )

    chord_voicing_query_helper: providers.Provider[ChordVoicingQueryHelper] = providers.Factory(
        ChordVoicingQueryHelper,
        fretting_service=fretting_service
    )
    
    # A singleton for the VoiceLeadingService, injecting its dependencies
    voice_leading_service: providers.Provider[VoiceLeadingService] = providers.Singleton(
        StandardVoiceLeadingService,
        chord_service=chord_service,
        fretting_service=fretting_service,
        voicing_characteristics_calculator=voicing_characteristics_calculator,
        voicing_selector=voicing_selector,
        chord_voicing_query_helper=chord_voicing_query_helper,
    )

    # A factory for the TabFormatter
    tab_formatter: providers.Provider[TabFormatter] = providers.Factory(
        TabStyleFormatter
    )
