from flask import Blueprint, request, jsonify
from datetime import datetime
import json
import os

experiments_bp = Blueprint('experiments', __name__)

EXPERIMENTS_FILE = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), 'data', 'experiments.json')

DEFAULT_EXPERIMENTS = [
    {
        'id': 'EXP001',
        'title': '搭建串联电路',
        'description': '将一个电池、两个电阻和一个灯泡串联起来，观察灯泡的亮度变化。学习串联电路的特点：电流处处相等，总电压等于各部分电压之和。',
        'difficulty': '简单',
        'isActive': True,
        'createdAt': datetime.now().isoformat(),
        'requiredElements': ['battery', 'resistor', 'resistor', 'bulb'],
        'expectedResult': '串联电路中电流处处相等，总电阻等于各电阻之和。根据欧姆定律 I = U/R，可以计算出电路中的电流。',
        'objectives': [
            '理解串联电路的连接方式',
            '掌握串联电路中电流和电压的规律',
            '学会使用欧姆定律进行计算'
        ],
        'hints': [
            '确保电池的正极和负极正确连接',
            '所有元件应该首尾相连',
            '检查是否形成了完整的闭合回路'
        ]
    },
    {
        'id': 'EXP002',
        'title': '搭建并联电路',
        'description': '将一个电池与两个并联的灯泡连接，观察并联电路的特点。学习并联电路中各支路电压相等，总电流等于各支路电流之和。',
        'difficulty': '中等',
        'isActive': True,
        'createdAt': datetime.now().isoformat(),
        'requiredElements': ['battery', 'bulb', 'bulb'],
        'expectedResult': '并联电路中各支路电压相等，总电流等于各支路电流之和。各支路独立工作，互不影响。',
        'objectives': [
            '理解并联电路的连接方式',
            '掌握并联电路中电流和电压的规律',
            '比较串联和并联电路的区别'
        ],
        'hints': [
            '灯泡应该并联在电池两端',
            '每个灯泡都有独立的电流路径',
            '注意导线的正确连接方式'
        ]
    },
    {
        'id': 'EXP003',
        'title': '探究欧姆定律',
        'description': '使用电池、电阻、电流表和电压表，探究电流与电压、电阻的关系。验证欧姆定律 I = U/R 的正确性。',
        'difficulty': '中等',
        'isActive': True,
        'createdAt': datetime.now().isoformat(),
        'requiredElements': ['battery', 'resistor', 'ammeter', 'voltmeter', 'switch'],
        'expectedResult': '当电阻一定时，电流与电压成正比；当电压一定时，电流与电阻成反比。即 I = U/R。',
        'objectives': [
            '理解欧姆定律的内容',
            '学会控制变量法进行实验探究',
            '掌握电流表和电压表的使用方法'
        ],
        'hints': [
            '电流表应该串联在电路中',
            '电压表应该并联在被测元件两端',
            '改变电阻值时，记录对应的电流和电压'
        ]
    },
    {
        'id': 'EXP004',
        'title': '开关控制电路',
        'description': '使用开关控制多个灯泡的亮灭。学习单刀双掷开关和多开关控制电路的设计。',
        'difficulty': '困难',
        'isActive': False,
        'createdAt': datetime.now().isoformat(),
        'requiredElements': ['battery', 'bulb', 'bulb', 'switch', 'switch'],
        'expectedResult': '开关可以独立控制不同的灯泡，实现电路的灵活控制。',
        'objectives': [
            '掌握开关在电路中的作用',
            '学会设计多开关控制电路',
            '理解串联和并联开关的区别'
        ],
        'hints': [
            '串联开关：所有开关闭合，电路才通',
            '并联开关：任一开关闭合，电路就通',
            '注意开关的引脚连接方式'
        ]
    }
]

def _load_experiments():
    try:
        if os.path.exists(EXPERIMENTS_FILE):
            with open(EXPERIMENTS_FILE, 'r', encoding='utf-8') as f:
                return json.load(f)
        else:
            os.makedirs(os.path.dirname(EXPERIMENTS_FILE), exist_ok=True)
            with open(EXPERIMENTS_FILE, 'w', encoding='utf-8') as f:
                json.dump(DEFAULT_EXPERIMENTS, f, ensure_ascii=False, indent=2)
            return DEFAULT_EXPERIMENTS
    except Exception:
        return DEFAULT_EXPERIMENTS

def _save_experiments(experiments):
    try:
        os.makedirs(os.path.dirname(EXPERIMENTS_FILE), exist_ok=True)
        with open(EXPERIMENTS_FILE, 'w', encoding='utf-8') as f:
            json.dump(experiments, f, ensure_ascii=False, indent=2)
        return True
    except Exception:
        return False


@experiments_bp.route('/', methods=['GET'])
def get_experiments():
    try:
        experiments = _load_experiments()
        
        active_only = request.args.get('activeOnly', 'false').lower() == 'true'
        
        if active_only:
            experiments = [exp for exp in experiments if exp.get('isActive', True)]
        
        return jsonify({
            'success': True,
            'experiments': experiments,
            'total': len(experiments)
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'获取实验列表失败: {str(e)}'
        }), 500


@experiments_bp.route('/<experiment_id>', methods=['GET'])
def get_experiment(experiment_id):
    try:
        experiments = _load_experiments()
        
        experiment = next((exp for exp in experiments if exp.get('id') == experiment_id), None)
        
        if not experiment:
            return jsonify({
                'success': False,
                'message': '实验不存在'
            }), 404
        
        return jsonify({
            'success': True,
            'experiment': experiment
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'获取实验详情失败: {str(e)}'
        }), 500


@experiments_bp.route('/', methods=['POST'])
def create_experiment():
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({
                'success': False,
                'message': '请求数据为空'
            }), 400
        
        experiments = _load_experiments()
        
        experiment_id = f'EXP{str(len(experiments) + 1).zfill(3)}'
        
        new_experiment = {
            'id': experiment_id,
            'title': data.get('title', ''),
            'description': data.get('description', ''),
            'difficulty': data.get('difficulty', '中等'),
            'isActive': data.get('isActive', True),
            'createdAt': datetime.now().isoformat(),
            'requiredElements': data.get('requiredElements', []),
            'expectedResult': data.get('expectedResult', ''),
            'objectives': data.get('objectives', []),
            'hints': data.get('hints', [])
        }
        
        if not new_experiment['title']:
            return jsonify({
                'success': False,
                'message': '实验标题不能为空'
            }), 400
        
        experiments.append(new_experiment)
        _save_experiments(experiments)
        
        return jsonify({
            'success': True,
            'message': '实验创建成功',
            'experiment': new_experiment
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'创建实验失败: {str(e)}'
        }), 500


@experiments_bp.route('/<experiment_id>', methods=['PUT'])
def update_experiment(experiment_id):
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({
                'success': False,
                'message': '请求数据为空'
            }), 400
        
        experiments = _load_experiments()
        
        index = next((i for i, exp in enumerate(experiments) if exp.get('id') == experiment_id), None)
        
        if index is None:
            return jsonify({
                'success': False,
                'message': '实验不存在'
            }), 404
        
        experiments[index].update({
            'title': data.get('title', experiments[index]['title']),
            'description': data.get('description', experiments[index]['description']),
            'difficulty': data.get('difficulty', experiments[index]['difficulty']),
            'isActive': data.get('isActive', experiments[index]['isActive']),
            'updatedAt': datetime.now().isoformat(),
            'requiredElements': data.get('requiredElements', experiments[index].get('requiredElements', [])),
            'expectedResult': data.get('expectedResult', experiments[index].get('expectedResult', '')),
            'objectives': data.get('objectives', experiments[index].get('objectives', [])),
            'hints': data.get('hints', experiments[index].get('hints', []))
        })
        
        _save_experiments(experiments)
        
        return jsonify({
            'success': True,
            'message': '实验更新成功',
            'experiment': experiments[index]
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'更新实验失败: {str(e)}'
        }), 500


@experiments_bp.route('/<experiment_id>', methods=['DELETE'])
def delete_experiment(experiment_id):
    try:
        experiments = _load_experiments()
        
        index = next((i for i, exp in enumerate(experiments) if exp.get('id') == experiment_id), None)
        
        if index is None:
            return jsonify({
                'success': False,
                'message': '实验不存在'
            }), 404
        
        deleted_experiment = experiments.pop(index)
        _save_experiments(experiments)
        
        return jsonify({
            'success': True,
            'message': '实验删除成功',
            'experiment': deleted_experiment
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'删除实验失败: {str(e)}'
        }), 500


@experiments_bp.route('/<experiment_id>/toggle', methods=['POST'])
def toggle_experiment(experiment_id):
    try:
        experiments = _load_experiments()
        
        index = next((i for i, exp in enumerate(experiments) if exp.get('id') == experiment_id), None)
        
        if index is None:
            return jsonify({
                'success': False,
                'message': '实验不存在'
            }), 404
        
        experiments[index]['isActive'] = not experiments[index].get('isActive', True)
        experiments[index]['updatedAt'] = datetime.now().isoformat()
        
        _save_experiments(experiments)
        
        return jsonify({
            'success': True,
            'message': f"实验已{'启用' if experiments[index]['isActive'] else '禁用'}",
            'isActive': experiments[index]['isActive']
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'操作失败: {str(e)}'
        }), 500
