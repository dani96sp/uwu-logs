import json
from dataclasses import dataclass
from typing import List, Dict, Any, Optional
from datetime import datetime

@dataclass
class CombatEvent:
    timestamp: str
    type: str
    source_guid: Optional[str] = None
    source: Optional[str] = None
    source_class: Optional[str] = None
    target_guid: Optional[str] = None
    target: Optional[str] = None
    target_class: Optional[str] = None
    spell_id: Optional[str] = None
    spell_name: Optional[str] = None
    school: Optional[str] = None
    amount: Optional[int] = None
    overkill: Optional[str] = None
    school_2: Optional[str] = None
    resisted: Optional[str] = None
    blocked: Optional[str] = None
    absorbed: Optional[str] = None
    critical: Optional[str] = None
    glancing: Optional[str] = None
    crushing: Optional[str] = None
    overheal: Optional[str] = None
    aura_type: Optional[str] = None
    miss_type: Optional[str] = None
    power_type: Optional[str] = None
    extra_amount: Optional[int] = None
    extra_spell_id: Optional[str] = None
    extra_spell_name: Optional[str] = None
    extra_school: Optional[str] = None
    fail_type: Optional[str] = None
    ranged_id: Optional[str] = None

    # Lista completa de tipos de eventos
    EVENT_TYPES = {
        'SPELL_DAMAGE': 'Daño de Hechizo',
        'SPELL_PERIODIC_DAMAGE': 'Daño Periódico',
        'RANGE_DAMAGE': 'Daño a Distancia',
        'SWING_DAMAGE': 'Daño de Melee',
        'ENVIRONMENTAL_DAMAGE': 'Daño Ambiental',
        'SPELL_HEAL': 'Curación',
        'SPELL_PERIODIC_HEAL': 'Curación Periódica',
        'SPELL_DISPEL': 'Disipación',
        'SPELL_STEAL': 'Robo de Beneficio',
        'SPELL_AURA_DISPELLED': 'Aura Disipada',
        'SPELL_INTERRUPT': 'Interrupción',
        'SPELL_AURA_APPLIED': 'Aura Aplicada',
        'SPELL_AURA_APPLIED_DOSE': 'Acumulación de Aura',
        'SPELL_AURA_REMOVED': 'Aura Eliminada',
        'SPELL_AURA_REMOVED_DOSE': 'Reducción de Aura',
        'SPELL_CAST_START': 'Inicio de Lanzamiento',
        'SPELL_CAST_SUCCESS': 'Lanzamiento Exitoso',
        'SPELL_MISSED': 'Hechizo Fallido',
        'SWING_MISSED': 'Ataque Fallido',
        'RANGE_MISSED': 'Disparo Fallido',
        'SPELL_ENERGIZE': 'Regeneración de Poder',
        'SPELL_DRAIN': 'Drenaje de Poder',
        'UNIT_DIED': 'Muerte',
        'PARTY_KILL': 'Muerte (Grupo)',
        'SPELL_SUMMON': 'Invocación',
        'SPELL_CREATE': 'Creación',
        'SPELL_RESURRECT': 'Resurrección'
    }

    @classmethod
    def get_event_types(cls) -> Dict[str, str]:
        """
        Devuelve un diccionario con todos los tipos de eventos y sus descripciones
        """
        return cls.EVENT_TYPES

    def matches_event_type(self, filter_value: str) -> bool:
        """
        Comprueba si el tipo de evento coincide con el filtro
        """
        if not filter_value:
            return True
            
        return filter_value == self.type

    @classmethod
    def from_log_line(cls, line: str, guid_to_name_func=None, classes_names: dict[str, str]=None) -> Optional['CombatEvent']:
        """
        Crea un CombatEvent desde una línea de log según la documentación de WoW
        """
        try:
            parts = [p.strip() for p in line.strip().split(',')]
            if len(parts) < 5:
                return None

            def safe_get(arr: list, index: int, to_int: bool = False) -> Optional[str]:
                """Obtiene un valor de un array de forma segura"""
                if index >= len(arr):
                    return None
                try:
                    if to_int:
                        return int(arr[index])
                    else:
                        return arr[index]
                except (ValueError, TypeError):
                    return None

            # Base parameters (ignorando sourceFlags y destFlags que no están en esta versión)
            # timestamp = 1, eventType = 2, sourceGUID = 3, sourceName = 4, destGUID = 5, destName = 6
            event_data = {
                'timestamp': safe_get(parts, 0),
                'type': safe_get(parts, 1),
                'source_guid': safe_get(parts, 2),
                'source': safe_get(parts, 3),
                'target_guid': safe_get(parts, 4),
                'target': safe_get(parts, 5),
                'spell_id': safe_get(parts, 6),
                'spell_name': safe_get(parts, 7),
                'school': safe_get(parts, 8)
            }
            # Convertir GUIDs a nombres si se proporciona la función
            if guid_to_name_func and (event_data['source'] == "nil" or event_data['target'] == "nil"):
                event_data['source'] = guid_to_name_func(event_data['source_guid'])
                event_data['target'] = guid_to_name_func(event_data['target_guid'])

            if classes_names:
                event_data['source_class'] = classes_names.get(event_data['source'], None)
                event_data['target_class'] = classes_names.get(event_data['target'], None)

            if event_data['target'] == "nil":
                event_data['target'] = ''

            # Manejar campos específicos según el tipo de evento
            if event_data['type'] in ['SPELL_DAMAGE', 'SPELL_PERIODIC_DAMAGE', 'SWING_DAMAGE', 'RANGE_DAMAGE']:
                event_data.update({
                    'amount': safe_get(parts, 9, to_int=True),
                    'overkill': safe_get(parts, 10),
                    'school_2': safe_get(parts, 11),
                    'resisted': safe_get(parts, 12),
                    'blocked': safe_get(parts, 13),
                    'absorbed': safe_get(parts, 14),
                    'critical': safe_get(parts, 15),
                    'glancing': safe_get(parts, 16),
                    'crushing': safe_get(parts, 17)
                })

            elif event_data['type'] in ['SPELL_HEAL', 'SPELL_PERIODIC_HEAL']:
                event_data.update({
                    'amount': safe_get(parts, 9, to_int=True),
                    'overheal': safe_get(parts, 10),
                    'absorbed': safe_get(parts, 11),
                    'critical': safe_get(parts, 12)
                })

            elif event_data['type'] in ['SPELL_MISSED', 'RANGE_MISSED', 'SPELL_PERIODIC_MISSED', 'SWING_MISSED']:
                event_data.update({
                    'miss_type': safe_get(parts, 9),
                    'amount': safe_get(parts, 10, to_int=True)
                })

            elif event_data['type'] in ['SPELL_AURA_APPLIED', 'SPELL_AURA_REMOVED', 'SPELL_AURA_REFRESH', 'SPELL_AURA_APPLIED_DOSE', 'SPELL_AURA_REMOVED_DOSE']:
                event_data.update({
                    'aura_type': safe_get(parts, 9),
                    'amount': safe_get(parts, 10, to_int=True)
                })

            elif event_data['type'] in ['SPELL_CAST_FAILED']:
                event_data.update({
                    'fail_type': safe_get(parts, 9)
                })

            elif event_data['type'] in ['SPELL_ENERGIZE', 'SPELL_DRAIN', 'SPELL_LEECH']:
                event_data.update({
                    'amount': safe_get(parts, 9, to_int=True),
                    'power_type': safe_get(parts, 10),
                    'extra_amount': safe_get(parts, 11, to_int=True)
                })

            elif event_data['type'] in ['SPELL_INTERRUPT', 'SPELL_DISPEL', 'SPELL_STOLEN']:
                event_data.update({
                    'amount': safe_get(parts, 9, to_int=True),
                    'extra_spell_id': safe_get(parts, 10),
                    'extra_spell_name': safe_get(parts, 11),
                    'extra_school': safe_get(parts, 12)
                })

            elif event_data['type'] in ['ENVIRONMENTAL_DAMAGE', 'SPELL_EXTRA_ATTACKS']:
                event_data.update({
                    'amount': safe_get(parts, 9, to_int=True)
                })

            # Crear y devolver el evento con todos los campos
            return cls(**event_data)

        except Exception as e:
            print(f"Error parsing log line: {e} | Line: {line}")
            return None

class CombatTimeline:
    EVENTS_PER_PAGE = 100  # Número de eventos por página

    def __init__(self, report=None):
        self.events = []
        self.filtered_events = []
        self.current_filter = None
        self.report = report
        self.total_events = 0
        self.total_pages = 0

    def add_event(self, event: CombatEvent):
        self.events.append(event)
        if self.matches_filter(event):
            self.filtered_events.append(event)
        self.total_events = len(self.events)
        self.total_pages = (self.total_events + self.EVENTS_PER_PAGE - 1) // self.EVENTS_PER_PAGE

    def set_filter(self, filter_type: str = None, filter_value: str = None):
        """
        Establece un filtro para los eventos
        filter_type puede ser: 'type', 'source', 'target', 'spell_name'
        """
        print(f"Setting filter: {filter_type}={filter_value}")
        
        # Si ambos son None o vacíos, limpiar el filtro
        if not filter_type or not filter_value:
            print("Clearing filter due to empty values")
            self.clear_filter()
            return

        self.current_filter = (filter_type, filter_value)
        self.apply_filter()

    def clear_filter(self):
        """
        Limpia el filtro actual y restaura todos los eventos
        """
        self.current_filter = None
        self.filtered_events = self.events.copy()
        self.total_events = len(self.filtered_events)
        self.total_pages = (self.total_events + self.EVENTS_PER_PAGE - 1) // self.EVENTS_PER_PAGE

    def matches_filter(self, event: CombatEvent) -> bool:
        """
        Comprueba si un evento coincide con el filtro actual
        """
        if not self.current_filter:
            return True
        
        filter_type, filter_value = self.current_filter
        #print(f"Checking filter: {filter_type}={filter_value} for event type={event.type}")
        
        # Manejo especial para filtros de tipo de evento
        if filter_type == 'type':
            result = event.type == filter_value
            #print(f"Type filter result: {result}")
            return result
            
        # Para otros tipos de filtro
        event_value = getattr(event, filter_type, None)
        result = bool(event_value and filter_value.lower() in event_value.lower())
        #print(f"Other filter result: {result}")
        return result

    def apply_filter(self):
        """
        Aplica el filtro actual a los eventos
        """
        print(f"Applying filter: {self.current_filter}")
        print(f"Total events before filter: {len(self.events)}")
        
        if not self.current_filter:
            self.filtered_events = self.events.copy()
        else:
            self.filtered_events = [
                event for event in self.events 
                if self.matches_filter(event)
            ]
        
        self.total_events = len(self.filtered_events)
        self.total_pages = (self.total_events + self.EVENTS_PER_PAGE - 1) // self.EVENTS_PER_PAGE
        print(f"Total events after filter: {self.total_events}")

    def get_events(self, page: int = 1, start_time: str = None, end_time: str = None) -> Dict[str, Any]:
        """
        Obtiene una página de eventos con información de paginación
        """
        events = self.filtered_events
        if start_time:
            events = [e for e in events if e.timestamp >= start_time]
        if end_time:
            events = [e for e in events if e.timestamp <= end_time]

        # Calcular paginación
        total_events = len(events)
        total_pages = max(1, (total_events + self.EVENTS_PER_PAGE - 1) // self.EVENTS_PER_PAGE)
        page = max(1, min(page, total_pages))  # Asegurar que la página está en rango
        start_idx = (page - 1) * self.EVENTS_PER_PAGE
        end_idx = start_idx + self.EVENTS_PER_PAGE

        # Obtener eventos de la página actual
        page_events = events[start_idx:end_idx]
        
        def format_event(e: CombatEvent) -> Dict[str, Any]:
            """Formatea un evento para la respuesta JSON"""
            # Creamos un diccionario base con todos los campos no nulos
            result = {k: v for k, v in e.__dict__.items() if v is not None}
            
            # Aseguramos que los campos principales siempre estén presentes
            result.update({
                'timestamp': e.timestamp,
                'type': e.type,
                'source': e.source,
                'target': e.target,
                'spell_name': e.spell_name
            })
            
            return result

        return {
            'events': [format_event(e) for e in page_events],
            'pagination': {
                'current_page': page,
                'total_pages': total_pages,
                'total_events': total_events,
                'events_per_page': self.EVENTS_PER_PAGE,
                'has_next': page < total_pages,
                'has_prev': page > 1
            }
        }

    def load_from_report(self, report, segment_start: int = None, segment_end: int = None):
        """
        Carga eventos desde un objeto report (THE_LOGS)
        """
        self.report = report
        self.events.clear()
        self.filtered_events.clear()

        if segment_start is None or segment_end is None:
            # Si no se especifican segmentos, usar todo el log
            logs_slice = report.LOGS
        else:
            logs_slice = report.LOGS[segment_start:segment_end]

        for line in logs_slice:
            event = CombatEvent.from_log_line(line, report.guid_to_name, classes_names=report.CLASSES_NAMES)
            if event:
                self.add_event(event)

        # Después de cargar nuevos eventos, reaplicar el filtro si existe
        if self.current_filter:
            self.apply_filter()
        else:
            self.clear_filter()

    def load_segment(self, segment_start: int, segment_end: int):
        """
        Carga eventos de un segmento específico del log
        """
        if not self.report:
            raise ValueError("No report loaded")
        
        self.events.clear()
        self.filtered_events.clear()
        self.load_from_report(self.report, segment_start, segment_end) 