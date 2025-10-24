import pandas as pd
import numpy as np
import json
from flask import Flask, request, jsonify
import io
import os

app = Flask(__name__)

def clean_dataframe(df):
    """清理 DataFrame 中的 NaN 值"""
    df = df.replace({np.nan: None})
    return df

def process_excel_file(file_content, sheet_name=None):
    """处理 Excel 文件"""
    try:
        if sheet_name:
            df = pd.read_excel(io.BytesIO(file_content), sheet_name=sheet_name)
        else:
            # 读取第一个工作表
            df = pd.read_excel(io.BytesIO(file_content))

        df = clean_dataframe(df)
        return df
    except Exception as e:
        raise Exception(f"Excel 文件处理失败: {str(e)}")

def process_csv_file(file_content):
    """处理 CSV 文件"""
    try:
        df = pd.read_csv(io.BytesIO(file_content))
        df = clean_dataframe(df)
        return df
    except Exception as e:
        raise Exception(f"CSV 文件处理失败: {str(e)}")

@app.route('/process-file', methods=['POST'])
def process_file():
    """处理上传的文件"""
    try:
        # 检查文件是否存在
        if 'file' not in request.files:
            return jsonify({
                'success': False,
                'message': '未找到上传的文件'
            }), 400

        file = request.files['file']
        if file.filename == '':
            return jsonify({
                'success': False,
                'message': '未选择文件'
            }), 400

        # 获取文件类型
        file_type = request.form.get('file_type', '').lower()
        sheet_name = request.form.get('sheet_name')

        # 根据文件扩展名确定类型
        filename = file.filename.lower()
        if not file_type:
            if filename.endswith(('.xlsx', '.xls')):
                file_type = 'excel'
            elif filename.endswith('.csv'):
                file_type = 'csv'
            else:
                return jsonify({
                    'success': False,
                    'message': '不支持的文件格式，请上传 Excel 或 CSV 文件'
                }), 400

        # 读取文件内容
        file_content = file.read()

        # 根据文件类型处理
        if file_type == 'excel':
            df = process_excel_file(file_content, sheet_name)
        elif file_type == 'csv':
            df = process_csv_file(file_content)
        else:
            return jsonify({
                'success': False,
                'message': '不支持的文件类型'
            }), 400

        # 转换为 JSON 格式
        data = df.to_dict('records')

        # 返回结果
        return jsonify({
            'success': True,
            'data': data,
            'message': '文件处理成功',
            'metadata': {
                'total_rows': len(data),
                'columns': df.columns.tolist(),
                'file_type': file_type,
                'file_name': file.filename
            }
        })

    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'文件处理失败: {str(e)}'
        }), 500

@app.route('/health', methods=['GET'])
def health_check():
    """健康检查端点"""
    return jsonify({'status': 'healthy'})

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port)