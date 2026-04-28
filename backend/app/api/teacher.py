from flask import Blueprint, request, jsonify
from datetime import datetime
import json
import os
import base64

teacher_bp = Blueprint('teacher', __name__)

ELEMENT_CONFIG_FILE = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), 'data', 'element_config.json')
STUDENTS_FILE = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), 'data', 'students.json')

DEFAULT_ELEMENT_CONFIG = [
    {'type': 'battery', 'name': '电池', 'icon': '🔋', 'defaultVoltage': 1.5, 'minVoltage': 0, 'maxVoltage': 12, 'pins': 2},
    {'type': 'resistor', 'name': '电阻', 'icon': '⚡', 'defaultResistance': 10, 'minResistance': 1, 'maxResistance': 1000, 'pins': 2},
    {'type': 'bulb', 'name': '灯泡', 'icon': '💡', 'defaultResistance': 20, 'minResistance': 5, 'maxResistance': 100, 'pins': 2},
    {'type': 'switch', 'name': '开关', 'icon': '🔘', 'pins': 4},
    {'type': 'wire', 'name': '导线', 'icon': '➖', 'resistance': 0, 'pins': 2},
    {'type': 'ammeter', 'name': '电流表', 'icon': '📊', 'pins': 2},
    {'type': 'voltmeter', 'name': '电压表', 'icon': '📈', 'pins': 2}
]

DEFAULT_STUDENTS = [
    {'id': 'STU001', 'name': '张三', 'class': '高一(1)班', 'submissions': 3, 'avgScore': 92},
    {'id': 'STU002', 'name': '李四', 'class': '高一(1)班', 'submissions': 2, 'avgScore': 88},
    {'id': 'STU003', 'name': '王五', 'class': '高一(1)班', 'submissions': 1, 'avgScore': 0},
    {'id': 'STU004', 'name': '赵六', 'class': '高一(2)班', 'submissions': 3, 'avgScore': 95},
    {'id': 'STU005', 'name': '钱七', 'class': '高一(2)班', 'submissions': 2, 'avgScore': 85}
]


def _load_element_config():
    try:
        if os.path.exists(ELEMENT_CONFIG_FILE):
            with open(ELEMENT_CONFIG_FILE, 'r', encoding='utf-8') as f:
                return json.load(f)
        else:
            os.makedirs(os.path.dirname(ELEMENT_CONFIG_FILE), exist_ok=True)
            with open(ELEMENT_CONFIG_FILE, 'w', encoding='utf-8') as f:
                json.dump(DEFAULT_ELEMENT_CONFIG, f, ensure_ascii=False, indent=2)
            return DEFAULT_ELEMENT_CONFIG
    except Exception:
        return DEFAULT_ELEMENT_CONFIG


def _save_element_config(config):
    try:
        os.makedirs(os.path.dirname(ELEMENT_CONFIG_FILE), exist_ok=True)
        with open(ELEMENT_CONFIG_FILE, 'w', encoding='utf-8') as f:
            json.dump(config, f, ensure_ascii=False, indent=2)
        return True
    except Exception:
        return False


def _load_students():
    try:
        if os.path.exists(STUDENTS_FILE):
            with open(STUDENTS_FILE, 'r', encoding='utf-8') as f:
                return json.load(f)
        else:
            os.makedirs(os.path.dirname(STUDENTS_FILE), exist_ok=True)
            with open(STUDENTS_FILE, 'w', encoding='utf-8') as f:
                json.dump(DEFAULT_STUDENTS, f, ensure_ascii=False, indent=2)
            return DEFAULT_STUDENTS
    except Exception:
        return DEFAULT_STUDENTS


def _save_students(students):
    try:
        os.makedirs(os.path.dirname(STUDENTS_FILE), exist_ok=True)
        with open(STUDENTS_FILE, 'w', encoding='utf-8') as f:
            json.dump(students, f, ensure_ascii=False, indent=2)
        return True
    except Exception:
        return False


@teacher_bp.route('/dashboard', methods=['GET'])
def get_dashboard():
    try:
        from app.api.experiments import _load_experiments
        from app.api.reports import _load_reports
        
        experiments = _load_experiments()
        reports = _load_reports()
        students = _load_students()
        
        active_experiments = [e for e in experiments if e.get('isActive', True)]
        graded_reports = [r for r in reports if r.get('status') == 'graded']
        
        avg_score = 0
        if graded_reports:
            scores = [r.get('score', 0) for r in graded_reports]
            avg_score = sum(scores) / len(scores)
        
        class_stats = {}
        for student in students:
            class_name = student.get('class', '未知班级')
            if class_name not in class_stats:
                class_stats[class_name] = {
                    'total': 0,
                    'submissions': 0,
                    'avgScore': 0
                }
            class_stats[class_name]['total'] += 1
            class_stats[class_name]['submissions'] += student.get('submissions', 0)
        
        return jsonify({
            'success': True,
            'dashboard': {
                'totalExperiments': len(experiments),
                'activeExperiments': len(active_experiments),
                'totalStudents': len(students),
                'totalReports': len(reports),
                'gradedReports': len(graded_reports),
                'averageScore': round(avg_score, 2),
                'classStatistics': class_stats,
                'recentActivities': [
                    {
                        'type': 'report_submitted',
                        'description': '张三提交了实验报告',
                        'time': '5分钟前'
                    },
                    {
                        'type': 'report_graded',
                        'description': '李四的报告已评分：90分',
                        'time': '15分钟前'
                    },
                    {
                        'type': 'experiment_created',
                        'description': '新实验"探究欧姆定律"已发布',
                        'time': '1小时前'
                    }
                ]
            }
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'获取仪表盘数据失败: {str(e)}'
        }), 500


@teacher_bp.route('/elements', methods=['GET'])
def get_element_config():
    try:
        config = _load_element_config()
        
        return jsonify({
            'success': True,
            'elements': config
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'获取元件配置失败: {str(e)}'
        }), 500


@teacher_bp.route('/elements/<element_type>', methods=['PUT'])
def update_element_config(element_type):
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({
                'success': False,
                'message': '请求数据为空'
            }), 400
        
        config = _load_element_config()
        
        index = next((i for i, elem in enumerate(config) if elem.get('type') == element_type), None)
        
        if index is None:
            return jsonify({
                'success': False,
                'message': '元件类型不存在'
            }), 404
        
        updates = {}
        if 'defaultVoltage' in data:
            updates['defaultVoltage'] = data['defaultVoltage']
        if 'defaultResistance' in data:
            updates['defaultResistance'] = data['defaultResistance']
        if 'pins' in data:
            updates['pins'] = data['pins']
        if 'minVoltage' in data:
            updates['minVoltage'] = data['minVoltage']
        if 'maxVoltage' in data:
            updates['maxVoltage'] = data['maxVoltage']
        if 'minResistance' in data:
            updates['minResistance'] = data['minResistance']
        if 'maxResistance' in data:
            updates['maxResistance'] = data['maxResistance']
        
        config[index].update(updates)
        _save_element_config(config)
        
        return jsonify({
            'success': True,
            'message': '元件配置已更新',
            'element': config[index]
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'更新元件配置失败: {str(e)}'
        }), 500


@teacher_bp.route('/students', methods=['GET'])
def get_students():
    try:
        students = _load_students()
        
        class_name = request.args.get('class')
        
        if class_name:
            students = [s for s in students if s.get('class') == class_name]
        
        return jsonify({
            'success': True,
            'students': students,
            'total': len(students)
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'获取学生列表失败: {str(e)}'
        }), 500


@teacher_bp.route('/students/<student_id>', methods=['GET'])
def get_student_detail(student_id):
    try:
        from app.api.reports import _load_reports
        
        students = _load_students()
        reports = _load_reports()
        
        student = next((s for s in students if s.get('id') == student_id), None)
        
        if not student:
            return jsonify({
                'success': False,
                'message': '学生不存在'
            }), 404
        
        student_reports = [r for r in reports if r.get('studentId') == student_id or r.get('studentName') == student.get('name')]
        
        return jsonify({
            'success': True,
            'student': student,
            'reports': student_reports
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'获取学生详情失败: {str(e)}'
        }), 500


@teacher_bp.route('/circuits/<circuit_id>', methods=['GET'])
def view_circuit(circuit_id):
    try:
        from app.api.circuit import load_circuit
        
        circuit_data = load_circuit(circuit_id)
        
        if not circuit_data:
            return jsonify({
                'success': False,
                'message': '电路不存在'
            }), 404
        
        return jsonify({
            'success': True,
            'circuit': circuit_data
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'获取电路数据失败: {str(e)}'
        }), 500


@teacher_bp.route('/export/reports', methods=['GET'])
def export_reports():
    try:
        from app.api.reports import _load_reports
        
        reports = _load_reports()
        
        export_data = {
            'exportTime': datetime.now().isoformat(),
            'totalReports': len(reports),
            'reports': reports
        }
        
        return jsonify({
            'success': True,
            'message': '导出成功',
            'data': export_data
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'导出报告失败: {str(e)}'
        }), 500


@teacher_bp.route('/experiments/batch', methods=['POST'])
def batch_create_experiments():
    try:
        data = request.get_json()
        
        if not data or 'experiments' not in data:
            return jsonify({
                'success': False,
                'message': '请求数据格式错误'
            }), 400
        
        from app.api.experiments import _load_experiments, _save_experiments
        
        experiments = _load_experiments()
        created_count = 0
        
        for exp_data in data['experiments']:
            experiment_id = f'EXP{str(len(experiments) + 1).zfill(3)}'
            
            new_experiment = {
                'id': experiment_id,
                'title': exp_data.get('title', ''),
                'description': exp_data.get('description', ''),
                'difficulty': exp_data.get('difficulty', '中等'),
                'isActive': exp_data.get('isActive', True),
                'createdAt': datetime.now().isoformat(),
                'requiredElements': exp_data.get('requiredElements', []),
                'expectedResult': exp_data.get('expectedResult', ''),
                'objectives': exp_data.get('objectives', []),
                'hints': exp_data.get('hints', [])
            }
            
            if new_experiment['title']:
                experiments.append(new_experiment)
                created_count += 1
        
        _save_experiments(experiments)
        
        return jsonify({
            'success': True,
            'message': f'成功创建 {created_count} 个实验'
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'批量创建实验失败: {str(e)}'
        }), 500
