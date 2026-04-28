import networkx as nx
import numpy as np
from typing import Dict, List, Tuple, Any, Optional


class CircuitAnalyzer:
    def __init__(self):
        self.elements: List[Dict] = []
        self.connections: List[Dict] = []
        self.graph = nx.Graph()
        self.node_map: Dict[str, int] = {}
        self.element_results: Dict[str, Dict] = {}
        
    def analyze(self, elements: List[Dict], connections: List[Dict]) -> Dict[str, Any]:
        self.elements = elements
        self.connections = connections
        self.element_results = {}
        
        if not self._validate_circuit():
            return {
                'validCircuit': False,
                'error': '电路无效，请检查元件和连接'
            }
        
        self._build_graph()
        
        if not self._check_closed_circuit():
            return {
                'validCircuit': False,
                'error': '电路未闭合，请确保形成完整的回路'
            }
        
        if self._check_short_circuit():
            return {
                'validCircuit': False,
                'error': '检测到短路！电池正负极直接连接，存在危险'
            }
        
        try:
            results = self._calculate_using_kirchhoff()
            return {
                'validCircuit': True,
                **results
            }
        except Exception as e:
            return {
                'validCircuit': False,
                'error': f'计算错误: {str(e)}'
            }
    
    def _validate_circuit(self) -> bool:
        if len(self.elements) == 0:
            return False
        
        has_battery = any(elem.get('type') == 'battery' for elem in self.elements)
        if not has_battery:
            return False
        
        return True
    
    def _build_graph(self):
        self.graph.clear()
        self.node_map.clear()
        
        node_counter = 0
        
        for elem in self.elements:
            elem_id = elem.get('id')
            pin_count = self._get_pin_count(elem)
            
            for pin_idx in range(pin_count):
                node_key = f"{elem_id}_pin{pin_idx}"
                if node_key not in self.node_map:
                    self.node_map[node_key] = node_counter
                    self.graph.add_node(node_counter, element_id=elem_id, pin_index=pin_idx)
                    node_counter += 1
        
        for connection in self.connections:
            from_info = connection.get('from', {})
            to_info = connection.get('to', {})
            
            from_key = f"{from_info.get('elementId')}_pin{from_info.get('pinIndex', 0)}"
            to_key = f"{to_info.get('elementId')}_pin{to_info.get('pinIndex', 0)}"
            
            if from_key in self.node_map and to_key in self.node_map:
                from_node = self.node_map[from_key]
                to_node = self.node_map[to_key]
                
                from_elem = self._find_element(from_info.get('elementId'))
                to_elem = self._find_element(to_info.get('elementId'))
                
                resistance = self._calculate_connection_resistance(from_elem, to_elem, connection)
                
                self.graph.add_edge(from_node, to_node, 
                                   weight=resistance,
                                   connection_id=connection.get('id'),
                                   from_elem=from_info.get('elementId'),
                                   to_elem=to_info.get('elementId'))
        
        self._merge_common_nodes()
    
    def _merge_common_nodes(self):
        for elem in self.elements:
            elem_id = elem.get('id')
            elem_type = elem.get('type')
            
            if elem_type == 'wire':
                pin_count = self._get_pin_count(elem)
                if pin_count >= 2:
                    nodes_to_merge = []
                    for pin_idx in range(pin_count):
                        node_key = f"{elem_id}_pin{pin_idx}"
                        if node_key in self.node_map:
                            nodes_to_merge.append(self.node_map[node_key])
                    
                    if len(nodes_to_merge) >= 2:
                        base_node = nodes_to_merge[0]
                        for node in nodes_to_merge[1:]:
                            neighbors = list(self.graph.neighbors(node))
                            for neighbor in neighbors:
                                if neighbor != base_node:
                                    edge_data = self.graph.get_edge_data(node, neighbor)
                                    if edge_data:
                                        self.graph.add_edge(base_node, neighbor, **edge_data)
                            self.graph.remove_node(node)
    
    def _get_pin_count(self, element: Dict) -> int:
        elem_type = element.get('type', '')
        if elem_type == 'switch':
            return 4
        return 2
    
    def _find_element(self, element_id: str) -> Optional[Dict]:
        for elem in self.elements:
            if elem.get('id') == element_id:
                return elem
        return None
    
    def _calculate_connection_resistance(self, from_elem: Optional[Dict], 
                                        to_elem: Optional[Dict],
                                        connection: Dict) -> float:
        total_resistance = 0
        
        if from_elem and from_elem.get('type') == 'wire':
            total_resistance += from_elem.get('resistance', 0)
        
        if to_elem and to_elem.get('type') == 'wire':
            total_resistance += to_elem.get('resistance', 0)
        
        if from_elem and from_elem.get('type') == 'switch':
            if not from_elem.get('isClosed', False):
                return float('inf')
        
        if to_elem and to_elem.get('type') == 'switch':
            if not to_elem.get('isClosed', False):
                return float('inf')
        
        return total_resistance if total_resistance > 0 else 0.001
    
    def _check_closed_circuit(self) -> bool:
        if self.graph.number_of_nodes() == 0:
            return False
        
        batteries = [elem for elem in self.elements if elem.get('type') == 'battery']
        
        for battery in batteries:
            battery_id = battery.get('id')
            battery_nodes = []
            
            for node_key, node_num in self.node_map.items():
                if node_key.startswith(f"{battery_id}_"):
                    battery_nodes.append(node_num)
            
            if len(battery_nodes) >= 2:
                for i in range(len(battery_nodes)):
                    for j in range(i + 1, len(battery_nodes)):
                        if nx.has_path(self.graph, battery_nodes[i], battery_nodes[j]):
                            path = nx.shortest_path(self.graph, battery_nodes[i], battery_nodes[j])
                            if len(path) >= 2:
                                return True
        
        return False
    
    def _check_short_circuit(self) -> bool:
        batteries = [elem for elem in self.elements if elem.get('type') == 'battery']
        
        for battery in batteries:
            battery_id = battery.get('id')
            battery_nodes = []
            
            for node_key, node_num in self.node_map.items():
                if node_key.startswith(f"{battery_id}_"):
                    battery_nodes.append(node_num)
            
            if len(battery_nodes) >= 2:
                try:
                    path = nx.shortest_path(self.graph, battery_nodes[0], battery_nodes[1], weight='weight')
                    
                    has_resistive_element = False
                    for node in path:
                        node_data = self.graph.nodes[node]
                        elem_id = node_data.get('element_id')
                        elem = self._find_element(elem_id)
                        
                        if elem:
                            elem_type = elem.get('type')
                            if elem_type in ['resistor', 'bulb', 'ammeter', 'voltmeter']:
                                has_resistive_element = True
                                break
                            if elem_type == 'switch' and not elem.get('isClosed', False):
                                return False
                    
                    if not has_resistive_element and len(path) <= 3:
                        return True
                        
                except nx.NetworkXNoPath:
                    continue
        
        return False
    
    def _calculate_using_kirchhoff(self) -> Dict[str, Any]:
        batteries = [elem for elem in self.elements if elem.get('type') == 'battery']
        resistive_elements = [elem for elem in self.elements 
                             if elem.get('type') in ['resistor', 'bulb']]
        switches = [elem for elem in self.elements if elem.get('type') == 'switch']
        
        total_voltage = sum(b.get('voltage', 1.5) for b in batteries)
        
        total_resistance = 0
        series_resistances = []
        
        for elem in resistive_elements:
            resistance = elem.get('resistance', 10)
            if resistance <= 0:
                resistance = 0.001
            series_resistances.append(resistance)
        
        all_switches_closed = all(s.get('isClosed', False) for s in switches) if switches else True
        
        if not all_switches_closed:
            return {
                'validCircuit': False,
                'error': '电路中有断开的开关，请闭合所有开关'
            }
        
        total_resistance = sum(series_resistances)
        
        if total_resistance <= 0:
            total_resistance = 0.001
        
        total_current = total_voltage / total_resistance
        
        element_results = {}
        
        for elem in self.elements:
            elem_id = elem.get('id')
            elem_type = elem.get('type')
            
            if elem_type == 'battery':
                voltage = elem.get('voltage', 1.5)
                element_results[elem_id] = {
                    'type': 'battery',
                    'voltage': voltage,
                    'current': total_current,
                    'power': voltage * total_current
                }
            
            elif elem_type in ['resistor', 'bulb']:
                resistance = elem.get('resistance', 10)
                if resistance <= 0:
                    resistance = 0.001
                voltage_drop = total_current * resistance
                element_results[elem_id] = {
                    'type': elem_type,
                    'resistance': resistance,
                    'current': total_current,
                    'voltage': voltage_drop,
                    'power': total_current * voltage_drop
                }
            
            elif elem_type == 'switch':
                element_results[elem_id] = {
                    'type': 'switch',
                    'isClosed': elem.get('isClosed', False),
                    'current': total_current if elem.get('isClosed', False) else 0
                }
            
            elif elem_type == 'wire':
                element_results[elem_id] = {
                    'type': 'wire',
                    'current': total_current,
                    'voltage': 0
                }
            
            elif elem_type == 'ammeter':
                element_results[elem_id] = {
                    'type': 'ammeter',
                    'current': total_current,
                    'voltage': 0
                }
            
            elif elem_type == 'voltmeter':
                element_results[elem_id] = {
                    'type': 'voltmeter',
                    'voltage': total_voltage,
                    'current': 0
                }
        
        return {
            'totalCurrent': total_current,
            'totalVoltage': total_voltage,
            'totalResistance': total_resistance,
            'elementResults': element_results,
            'currentFlow': total_current > 0
        }


class AdvancedCircuitAnalyzer(CircuitAnalyzer):
    def _calculate_using_kirchhoff(self) -> Dict[str, Any]:
        nodes = list(self.graph.nodes())
        node_count = len(nodes)
        
        if node_count < 2:
            return super()._calculate_using_kirchhoff()
        
        node_to_idx = {node: i for i, node in enumerate(nodes)}
        
        A = np.zeros((node_count - 1, node_count - 1))
        B = np.zeros(node_count - 1)
        
        batteries = [elem for elem in self.elements if elem.get('type') == 'battery']
        total_voltage = sum(b.get('voltage', 1.5) for b in batteries)
        
        for i, node in enumerate(nodes[:-1]):
            neighbors = list(self.graph.neighbors(node))
            
            for neighbor in neighbors:
                edge_data = self.graph.get_edge_data(node, neighbor)
                resistance = edge_data.get('weight', 0.001)
                
                if resistance <= 0:
                    resistance = 0.001
                
                conductance = 1.0 / resistance
                
                if neighbor == nodes[-1]:
                    A[i, i] += conductance
                else:
                    j = node_to_idx[neighbor]
                    A[i, i] += conductance
                    A[i, j] -= conductance
            
            node_data = self.graph.nodes[node]
            elem_id = node_data.get('element_id')
            elem = self._find_element(elem_id)
            
            if elem and elem.get('type') == 'battery':
                B[i] += elem.get('voltage', 1.5) / 0.001
        
        try:
            if node_count > 1:
                voltages = np.linalg.solve(A, B)
                voltages = np.append(voltages, 0)
            else:
                voltages = [0]
            
        except np.linalg.LinAlgError:
            return super()._calculate_using_kirchhoff()
        
        total_current = 0
        total_resistance = 0
        element_results = {}
        
        resistive_elements = [elem for elem in self.elements 
                             if elem.get('type') in ['resistor', 'bulb']]
        
        if resistive_elements:
            total_resistance = sum(elem.get('resistance', 10) for elem in resistive_elements)
            if total_resistance <= 0:
                total_resistance = 0.001
            total_current = total_voltage / total_resistance
        
        for elem in self.elements:
            elem_id = elem.get('id')
            elem_type = elem.get('type')
            
            if elem_type == 'battery':
                voltage = elem.get('voltage', 1.5)
                element_results[elem_id] = {
                    'type': 'battery',
                    'voltage': voltage,
                    'current': total_current,
                    'power': voltage * total_current
                }
            
            elif elem_type in ['resistor', 'bulb']:
                resistance = elem.get('resistance', 10)
                if resistance <= 0:
                    resistance = 0.001
                voltage_drop = total_current * resistance
                element_results[elem_id] = {
                    'type': elem_type,
                    'resistance': resistance,
                    'current': total_current,
                    'voltage': voltage_drop,
                    'power': total_current * voltage_drop
                }
            
            elif elem_type == 'switch':
                element_results[elem_id] = {
                    'type': 'switch',
                    'isClosed': elem.get('isClosed', False),
                    'current': total_current if elem.get('isClosed', False) else 0
                }
            
            elif elem_type == 'wire':
                element_results[elem_id] = {
                    'type': 'wire',
                    'current': total_current,
                    'voltage': 0
                }
            
            elif elem_type == 'ammeter':
                element_results[elem_id] = {
                    'type': 'ammeter',
                    'current': total_current,
                    'voltage': 0
                }
            
            elif elem_type == 'voltmeter':
                element_results[elem_id] = {
                    'type': 'voltmeter',
                    'voltage': total_voltage,
                    'current': 0
                }
        
        return {
            'totalCurrent': total_current,
            'totalVoltage': total_voltage,
            'totalResistance': total_resistance,
            'elementResults': element_results,
            'currentFlow': total_current > 0
        }


def analyze_circuit(elements: List[Dict], connections: List[Dict]) -> Dict[str, Any]:
    analyzer = AdvancedCircuitAnalyzer()
    return analyzer.analyze(elements, connections)
