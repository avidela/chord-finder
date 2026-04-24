from dependency_injector import containers, providers

from implementations.chords import PyChordChordService
from implementations.formatters import TabStyleFormatter
from implementations.guitar import FretSpanFilter, StandardTuningFrettingService
from implementations.voice_leading import StandardVoiceLeadingService
from implementations.voicing_characteristics import VoicingCharacteristicsCalculator
from implementations.voicing_selector import VoicingSelector
from implementations.chord_voicing_query_helper import ChordVoicingQueryHelper
from implementations.key_service import DiatonicKeyService
from implementations.theory_service import PychordTheoryService
from implementations.voicing_seeder import VoicingSeeder
from implementations.fingering_calculator import FingeringCalculator
from implementations.voicing_namer import CompositeNamer, PositionComponent, StringCountComponent, FretDisplayComponent
from services import ChordService, FrettingService, PlayabilityFilter, TabFormatter
from services import VoiceLeadingService, KeyService, TheoryService, VoicingNamer


class Container(containers.DeclarativeContainer):
    config = providers.Configuration()

    playability_filters = providers.List(
        providers.Singleton(FretSpanFilter, max_span=config.playability.max_fret_span)
    )

    chord_service: providers.Provider[ChordService] = providers.Factory(
        PyChordChordService
    )

    fretting_service: providers.Provider[FrettingService] = providers.Singleton(
        StandardTuningFrettingService, playability_filters=playability_filters
    )

    characteristics = providers.Factory(VoicingCharacteristicsCalculator)

    voicing_selector = providers.Factory(
        VoicingSelector, characteristics_calculator=characteristics
    )

    fingering_calculator = providers.Factory(FingeringCalculator)

    namer_components = providers.List(
        providers.Factory(PositionComponent),
        providers.Factory(StringCountComponent),
        providers.Factory(FretDisplayComponent),
    )

    voicing_namer: providers.Provider[VoicingNamer] = providers.Singleton(
        CompositeNamer, components=namer_components
    )

    query_helper = providers.Factory(
        ChordVoicingQueryHelper,
        fretting_service=fretting_service,
        fingering_calculator=fingering_calculator,
        voicing_namer=voicing_namer,
    )

    voice_leading_service: providers.Provider[VoiceLeadingService] = providers.Singleton(
        StandardVoiceLeadingService,
        chord_service=chord_service,
        voicing_characteristics_calculator=characteristics,
        voicing_selector=voicing_selector,
        chord_voicing_query_helper=query_helper,
    )

    key_service: providers.Provider[KeyService] = providers.Factory(
        DiatonicKeyService
    )

    theory_service: providers.Provider[TheoryService] = providers.Factory(
        PychordTheoryService
    )

    tab_formatter: providers.Provider[TabFormatter] = providers.Factory(
        TabStyleFormatter
    )

    voicing_seeder: providers.Provider[VoicingSeeder] = providers.Factory(
        VoicingSeeder,
        fretting_service=fretting_service,
        chord_service=chord_service,
        fingering_calculator=fingering_calculator,
        voicing_namer=voicing_namer,
    )
