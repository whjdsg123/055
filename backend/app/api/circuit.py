from flask import Blueprint, request, jsonify
from app.utils.circuit_analyzer import analyze_circuit
from app.models.circuit import CircuitElement, CircuitConnection, save_circuit, load_circuit

circuit_bp = Blueprint('circuit', __name__)

@circuit_bp.route('/analyze', methods=['POST'])
def analyze():
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({
                'validCircuit': False,
                'error': '请求数据为空'
            }), 400
        
        elements = data.get('elements', [])
        connections = data.get('connections', [])
        
        if not elements:
            return jsonify({
                'validCircuit': False,
                'error': '请添加元件到电路中'
            }), 400
        
        has_battery = any(elem.get('type') == 'battery' for elem in elements)
        if not has_battery:
            return jsonify({
                'validCircuit': False,
                'error': '电路中缺少电源（电池）'
            }), 400
        
        result = analyze_circuit(elements, connections)
        
        return jsonify(result)
        
    except Exception as e:
        return jsonify({
            'validCircuit': False,
            'error': f'服务器内部错误: {str(e)}'
        }), 500


@circuit_bp.route('/validate', methods=['POST'])
def validate():
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({
                'valid': False,
                'errors': ['请求数据为空']
            }), 400
        
        elements = data.get('elements', [])
        connections = data.get('connections', [])
        
        errors = []
        
        if not elements:
            errors.append('请添加元件到电路中')
        else:
            has_battery = any(elem.get('type') == 'battery' for elem in elements)
            if not has_battery:
                errors.append('电路中缺少电源（电池）')
            
            bulbs = [elem for elem in elements if elem.get('type') == 'bulb']
            resistors = [elem for elem in elements if elem.get('type') == 'resistor']
            
            if not bulbs and not resistors:
                errors.append('电路中缺少负载（灯泡或电阻）')
        
        if not connections:
            errors.append('请连接元件引脚形成完整电路')
        
        return jsonify({
            'valid': len(errors) == 0,
            'errors': errors
        })
        
    except Exception as e:
        return jsonify({
            'valid': False,
            'errors': [f'验证错误: {str(e)}']
        }), 500


@circuit_bp.route('/save', methods=['POST'])
def save():
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({
                'success': False,
                'message': '请求数据为空'
            }), 400
        
        circuit_id = data.get('circuitId')
        elements = data.get('elements', [])
        connections = data.get('connections', [])
        name = data.get('name', f'电路_{len(elements)}个元件')
        
        saved_id = save_circuit(circuit_id, name, elements, connections)
        
        return jsonify({
            'success': True,
            'message': '电路已保存',
            'circuitId': saved_id
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'保存失败: {str(e)}'
        }), 500


@circuit_bp.route('/load/<circuit_id>', methods=['GET'])
def load(circuit_id):
    try:
        circuit = load_circuit(circuit_id)
        
        if not circuit:
            return jsonify({
                'success': False,
                'message': '电路不存在'
            }), 404
        
        return jsonify({
            'success': True,
            'circuit': circuit
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'加载失败: {str(e)}'
        }), 500


@circuit_bp.route('/elements', methods=['GET'])
def get_elements():
    elements_library = [
        {
            'type': 'battery',
            'name': '电池',
            'icon': '🔋',
            'pins': 2,
            'defaultVoltage': 1.5,
            'unit': 'V',
            'description': '直流电源，提供电压'
        },
        {
            'type': 'resistor',
            'name': '电阻',
            'icon': '⚡',
            'pins': 2,
            'defaultResistance': 10,
            'unit': 'Ω',
            'description': '阻碍电流流动'
        },
        {
            'type': 'bulb',
            'name': '灯泡',
            'icon': '💡',
            'pins': 2,
            'defaultResistance': 20,
            'unit': 'Ω',
            'description': '发光元件，亮度随电流变化'
        },
        {
            'type': 'switch',
            'name': '开关',
            'icon': '🔘',
            'pins': 4,
            'isClosed': False,
            'description': '控制电路通断'
        },
        {
            'type': 'wire',
            'name': '导线',
            'icon': '➖',
            'pins': 2,
            'resistance': 0,
            'description': '连接元件引脚'
        },
        {
            'type': 'ammeter',
            'name': '电流表',
            'icon': '📊',
            'pins': 2,
            'type': 'meter',
            'description': '测量电路中的电流'
        },
        {
            'type': 'voltmeter',
            'name': '电压表',
            'icon': '📈',
            'pins': 2,
            'type': 'meter',
            'description': '测量两点间的电压'
        }
    ]
    
    return jsonify({
        'success': True,
        'elements': elements_library
    })
