from dataclasses import dataclass, field
from typing import List, Dict, Any, Optional
from datetime import datetime
import json
import os
import uuid

CIRCUITS_FILE = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), 'data', 'circuits.json')


@dataclass
class CircuitElement:
    id: str
    type: str
    name: str
    x: float
    y: float
    rotation: float = 0.0
    voltage: Optional[float] = None
    resistance: Optional[float] = None
    isClosed: Optional[bool] = None
    
    def to_dict(self) -> Dict[str, Any]:
        result = {
            'id': self.id,
            'type': self.type,
            'name': self.name,
            'x': self.x,
            'y': self.y,
            'rotation': self.rotation
        }
        
        if self.voltage is not None:
            result['voltage'] = self.voltage
        if self.resistance is not None:
            result['resistance'] = self.resistance
        if self.isClosed is not None:
            result['isClosed'] = self.isClosed
        
        return result
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'CircuitElement':
        return cls(
            id=data.get('id', str(uuid.uuid4())),
            type=data.get('type', ''),
            name=data.get('name', ''),
            x=data.get('x', 0.0),
            y=data.get('y', 0.0),
            rotation=data.get('rotation', 0.0),
            voltage=data.get('voltage'),
            resistance=data.get('resistance'),
            isClosed=data.get('isClosed')
        )


@dataclass
class CircuitConnection:
    id: str
    from_element_id: str
    from_pin_index: int
    to_element_id: str
    to_pin_index: int
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'id': self.id,
            'from': {
                'elementId': self.from_element_id,
                'pinIndex': self.from_pin_index
            },
            'to': {
                'elementId': self.to_element_id,
                'pinIndex': self.to_pin_index
            }
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'CircuitConnection':
        from_info = data.get('from', {})
        to_info = data.get('to', {})
        
        return cls(
            id=data.get('id', str(uuid.uuid4())),
            from_element_id=from_info.get('elementId', ''),
            from_pin_index=from_info.get('pinIndex', 0),
            to_element_id=to_info.get('elementId', ''),
            to_pin_index=to_info.get('pinIndex', 0)
        )


@dataclass
class Circuit:
    id: str
    name: str
    elements: List[CircuitElement] = field(default_factory=list)
    connections: List[CircuitConnection] = field(default_factory=list)
    created_at: datetime = field(default_factory=datetime.now)
    updated_at: datetime = field(default_factory=datetime.now)
    experiment_id: Optional[str] = None
    student_id: Optional[str] = None
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'id': self.id,
            'name': self.name,
            'elements': [elem.to_dict() for elem in self.elements],
            'connections': [conn.to_dict() for conn in self.connections],
            'createdAt': self.created_at.isoformat() if self.created_at else None,
            'updatedAt': self.updated_at.isoformat() if self.updated_at else None,
            'experimentId': self.experiment_id,
            'studentId': self.student_id
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Circuit':
        elements = [CircuitElement.from_dict(elem) for elem in data.get('elements', [])]
        connections = [CircuitConnection.from_dict(conn) for conn in data.get('connections', [])]
        
        created_at = None
        if data.get('createdAt'):
            try:
                created_at = datetime.fromisoformat(data['createdAt'])
            except (ValueError, TypeError):
                created_at = datetime.now()
        
        updated_at = None
        if data.get('updatedAt'):
            try:
                updated_at = datetime.fromisoformat(data['updatedAt'])
            except (ValueError, TypeError):
                updated_at = datetime.now()
        
        return cls(
            id=data.get('id', str(uuid.uuid4())),
            name=data.get('name', '未命名电路'),
            elements=elements,
            connections=connections,
            created_at=created_at,
            updated_at=updated_at,
            experiment_id=data.get('experimentId'),
            student_id=data.get('studentId')
        )


def _load_circuits() -> List[Dict[str, Any]]:
    try:
        if os.path.exists(CIRCUITS_FILE):
            with open(CIRCUITS_FILE, 'r', encoding='utf-8') as f:
                return json.load(f)
        else:
            os.makedirs(os.path.dirname(CIRCUITS_FILE), exist_ok=True)
            with open(CIRCUITS_FILE, 'w', encoding='utf-8') as f:
                json.dump([], f, ensure_ascii=False, indent=2)
            return []
    except Exception:
        return []


def _save_circuits(circuits: List[Dict[str, Any]]) -> bool:
    try:
        os.makedirs(os.path.dirname(CIRCUITS_FILE), exist_ok=True)
        with open(CIRCUITS_FILE, 'w', encoding='utf-8') as f:
            json.dump(circuits, f, ensure_ascii=False, indent=2)
        return True
    except Exception:
        return False


def save_circuit(circuit_id: Optional[str], name: str, 
                 elements: List[Dict], connections: List[Dict],
                 experiment_id: Optional[str] = None,
                 student_id: Optional[str] = None) -> str:
    circuits = _load_circuits()
    
    if circuit_id:
        index = next((i for i, c in enumerate(circuits) if c.get('id') == circuit_id), None)
        
        if index is not None:
            circuits[index].update({
                'name': name,
                'elements': elements,
                'connections': connections,
                'updatedAt': datetime.now().isoformat()
            })
            _save_circuits(circuits)
            return circuit_id
    
    new_id = f'CIR{str(len(circuits) + 1).zfill(6)}'
    
    new_circuit = {
        'id': new_id,
        'name': name,
        'elements': elements,
        'connections': connections,
        'createdAt': datetime.now().isoformat(),
        'updatedAt': datetime.now().isoformat(),
        'experimentId': experiment_id,
        'studentId': student_id
    }
    
    circuits.append(new_circuit)
    _save_circuits(circuits)
    
    return new_id


def load_circuit(circuit_id: str) -> Optional[Dict[str, Any]]:
    circuits = _load_circuits()
    
    circuit = next((c for c in circuits if c.get('id') == circuit_id), None)
    
    if circuit:
        return circuit
    
    return None


def load_circuits_by_student(student_id: str) -> List[Dict[str, Any]]:
    circuits = _load_circuits()
    return [c for c in circuits if c.get('studentId') == student_id]


def load_circuits_by_experiment(experiment_id: str) -> List[Dict[str, Any]]:
    circuits = _load_circuits()
    return [c for c in circuits if c.get('experimentId') == experiment_id]


def delete_circuit(circuit_id: str) -> bool:
    circuits = _load_circuits()
    
    index = next((i for i, c in enumerate(circuits) if c.get('id') == circuit_id), None)
    
    if index is not None:
        circuits.pop(index)
        _save_circuits(circuits)
        return True
    
    return False


def validate_element(element: Dict) -> List[str]:
    errors = []
    
    if not element.get('type'):
        errors.append('元件类型不能为空')
    
    if not element.get('id'):
        errors.append('元件ID不能为空')
    
    valid_types = ['battery', 'resistor', 'bulb', 'switch', 'wire', 'ammeter', 'voltmeter']
    if element.get('type') not in valid_types:
        errors.append(f'无效的元件类型: {element.get("type")}')
    
    elem_type = element.get('type')
    if elem_type == 'battery':
        if element.get('voltage') is None or element.get('voltage') <= 0:
            errors.append('电池电压必须大于0')
    
    if elem_type in ['resistor', 'bulb']:
        if element.get('resistance') is None or element.get('resistance') < 0:
            errors.append(f'{elem_type}电阻不能为负数')
    
    if elem_type == 'switch':
        if element.get('isClosed') is None:
            errors.append('开关状态未设置')
    
    return errors


def validate_connection(connection: Dict, elements: List[Dict]) -> List[str]:
    errors = []
    
    if not connection.get('from') or not connection.get('to'):
        errors.append('连接信息不完整')
        return errors
    
    from_info = connection.get('from', {})
    to_info = connection.get('to', {})
    
    from_element_id = from_info.get('elementId')
    to_element_id = to_info.get('elementId')
    
    if not from_element_id or not to_element_id:
        errors.append('连接的元件ID不能为空')
        return errors
    
    element_ids = [elem.get('id') for elem in elements]
    if from_element_id not in element_ids:
        errors.append(f'源元件不存在: {from_element_id}')
    if to_element_id not in element_ids:
        errors.append(f'目标元件不存在: {to_element_id}')
    
    if from_element_id == to_element_id:
        errors.append('不能连接同一个元件的引脚')
    
    return errors
