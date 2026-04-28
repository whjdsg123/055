from flask import Blueprint, request, jsonify
from datetime import datetime
import json
import os
import uuid

reports_bp = Blueprint('reports', __name__)

REPORTS_FILE = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), 'data', 'reports.json')

def _load_reports():
    try:
        if os.path.exists(REPORTS_FILE):
            with open(REPORTS_FILE, 'r', encoding='utf-8') as f:
                return json.load(f)
        else:
            os.makedirs(os.path.dirname(REPORTS_FILE), exist_ok=True)
            default_reports = [
                {
                    'id': 'RPT001',
                    'studentName': '张三',
                    'experimentName': '搭建串联电路',
                    'purpose': '验证串联电路的电流和电压关系',
                    'data': '总电流: 0.0375 A\n总电压: 1.5 V\n总电阻: 40 Ω',
                    'conclusion': '串联电路中电流处处相等，总电压等于各部分电压之和。',
                    'submitTime': datetime.now().isoformat(),
                    'status': 'graded',
                    'score': 95,
                    'teacherComment': '实验数据准确，结论正确。',
                    'circuitData': {
                        'elements': [
                            {'type': 'battery', 'voltage': 1.5},
                            {'type': 'resistor', 'resistance': 10},
                            {'type': 'resistor', 'resistance': 10},
                            {'type': 'bulb', 'resistance': 20}
                        ],
                        'results': {
                            'validCircuit': True,
                            'totalCurrent': 0.0375,
                            'totalVoltage': 1.5,
                            'totalResistance': 40
                        }
                    }
                }
            ]
            with open(REPORTS_FILE, 'w', encoding='utf-8') as f:
                json.dump(default_reports, f, ensure_ascii=False, indent=2)
            return default_reports
    except Exception:
        return []

def _save_reports(reports):
    try:
        os.makedirs(os.path.dirname(REPORTS_FILE), exist_ok=True)
        with open(REPORTS_FILE, 'w', encoding='utf-8') as f:
            json.dump(reports, f, ensure_ascii=False, indent=2)
        return True
    except Exception:
        return False


@reports_bp.route('/', methods=['GET'])
def get_reports():
    try:
        reports = _load_reports()
        
        student_id = request.args.get('studentId')
        experiment_id = request.args.get('experimentId')
        status = request.args.get('status')
        
        if student_id:
            reports = [r for r in reports if r.get('studentId') == student_id]
        if experiment_id:
            reports = [r for r in reports if r.get('experimentId') == experiment_id]
        if status:
            reports = [r for r in reports if r.get('status') == status]
        
        return jsonify({
            'success': True,
            'reports': reports,
            'total': len(reports)
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'获取报告列表失败: {str(e)}'
        }), 500


@reports_bp.route('/<report_id>', methods=['GET'])
def get_report(report_id):
    try:
        reports = _load_reports()
        
        report = next((r for r in reports if r.get('id') == report_id), None)
        
        if not report:
            return jsonify({
                'success': False,
                'message': '报告不存在'
            }), 404
        
        return jsonify({
            'success': True,
            'report': report
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'获取报告详情失败: {str(e)}'
        }), 500


@reports_bp.route('/', methods=['POST'])
def create_report():
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({
                'success': False,
                'message': '请求数据为空'
            }), 400
        
        reports = _load_reports()
        
        report_id = f'RPT{str(len(reports) + 1).zfill(3)}'
        
        new_report = {
            'id': report_id,
            'studentId': data.get('studentId', 'STU001'),
            'studentName': data.get('studentName', '匿名学生'),
            'experimentId': data.get('experimentId'),
            'experimentName': data.get('experimentName', ''),
            'purpose': data.get('purpose', ''),
            'data': data.get('data', ''),
            'conclusion': data.get('conclusion', ''),
            'submitTime': datetime.now().isoformat(),
            'status': 'submitted',
            'score': None,
            'teacherComment': None,
            'circuitData': data.get('circuitData', {})
        }
        
        if not new_report['experimentName']:
            return jsonify({
                'success': False,
                'message': '实验名称不能为空'
            }), 400
        
        reports.append(new_report)
        _save_reports(reports)
        
        return jsonify({
            'success': True,
            'message': '报告提交成功',
            'report': new_report
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'提交报告失败: {str(e)}'
        }), 500


@reports_bp.route('/<report_id>', methods=['PUT'])
def update_report(report_id):
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({
                'success': False,
                'message': '请求数据为空'
            }), 400
        
        reports = _load_reports()
        
        index = next((i for i, r in enumerate(reports) if r.get('id') == report_id), None)
        
        if index is None:
            return jsonify({
                'success': False,
                'message': '报告不存在'
            }), 404
        
        if reports[index].get('status') == 'graded':
            return jsonify({
                'success': False,
                'message': '已评分的报告不能修改'
            }), 400
        
        updates = {
            'purpose': data.get('purpose', reports[index].get('purpose', '')),
            'data': data.get('data', reports[index].get('data', '')),
            'conclusion': data.get('conclusion', reports[index].get('conclusion', '')),
            'updatedAt': datetime.now().isoformat()
        }
        
        reports[index].update(updates)
        _save_reports(reports)
        
        return jsonify({
            'success': True,
            'message': '报告更新成功',
            'report': reports[index]
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'更新报告失败: {str(e)}'
        }), 500


@reports_bp.route('/<report_id>/grade', methods=['POST'])
def grade_report(report_id):
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({
                'success': False,
                'message': '请求数据为空'
            }), 400
        
        reports = _load_reports()
        
        index = next((i for i, r in enumerate(reports) if r.get('id') == report_id), None)
        
        if index is None:
            return jsonify({
                'success': False,
                'message': '报告不存在'
            }), 404
        
        score = data.get('score')
        comment = data.get('comment', '')
        
        if score is None:
            return jsonify({
                'success': False,
                'message': '请输入评分'
            }), 400
        
        if not isinstance(score, (int, float)) or score < 0 or score > 100:
            return jsonify({
                'success': False,
                'message': '评分必须在 0-100 之间'
            }), 400
        
        reports[index].update({
            'score': score,
            'teacherComment': comment,
            'status': 'graded',
            'gradedAt': datetime.now().isoformat()
        })
        
        _save_reports(reports)
        
        return jsonify({
            'success': True,
            'message': '评分成功',
            'report': reports[index]
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'评分失败: {str(e)}'
        }), 500


@reports_bp.route('/<report_id>', methods=['DELETE'])
def delete_report(report_id):
    try:
        reports = _load_reports()
        
        index = next((i for i, r in enumerate(reports) if r.get('id') == report_id), None)
        
        if index is None:
            return jsonify({
                'success': False,
                'message': '报告不存在'
            }), 404
        
        deleted_report = reports.pop(index)
        _save_reports(reports)
        
        return jsonify({
            'success': True,
            'message': '报告删除成功',
            'report': deleted_report
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'删除报告失败: {str(e)}'
        }), 500


@reports_bp.route('/statistics', methods=['GET'])
def get_statistics():
    try:
        reports = _load_reports()
        
        total_reports = len(reports)
        graded_reports = [r for r in reports if r.get('status') == 'graded']
        submitted_reports = [r for r in reports if r.get('status') == 'submitted']
        draft_reports = [r for r in reports if r.get('status') == 'draft']
        
        avg_score = 0
        if graded_reports:
            scores = [r.get('score', 0) for r in graded_reports]
            avg_score = sum(scores) / len(scores)
        
        experiment_stats = {}
        for report in reports:
            exp_name = report.get('experimentName', '未知实验')
            if exp_name not in experiment_stats:
                experiment_stats[exp_name] = {
                    'total': 0,
                    'graded': 0,
                    'submitted': 0,
                    'avgScore': 0
                }
            experiment_stats[exp_name]['total'] += 1
            
            if report.get('status') == 'graded':
                experiment_stats[exp_name]['graded'] += 1
            elif report.get('status') == 'submitted':
                experiment_stats[exp_name]['submitted'] += 1
        
        for exp_name, stats in experiment_stats.items():
            if stats['graded'] > 0:
                exp_reports = [r for r in reports if r.get('experimentName') == exp_name and r.get('status') == 'graded']
                scores = [r.get('score', 0) for r in exp_reports]
                stats['avgScore'] = sum(scores) / len(scores)
        
        return jsonify({
            'success': True,
            'statistics': {
                'totalReports': total_reports,
                'gradedReports': len(graded_reports),
                'submittedReports': len(submitted_reports),
                'draftReports': len(draft_reports),
                'averageScore': round(avg_score, 2),
                'experimentStats': experiment_stats
            }
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'获取统计数据失败: {str(e)}'
        }), 500
