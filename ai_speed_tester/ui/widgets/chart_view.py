import matplotlib.pyplot as plt
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from PyQt5.QtWidgets import QDialog, QVBoxLayout

class ChartDialog(QDialog):
    def __init__(self, stats_data, parent=None):
        super().__init__(parent)
        self.setWindowTitle("模型性能对比分析")
        self.resize(1000, 600)
        
        # --- 核心修复：设置中文字体 ---
        # 尝试使用微软雅黑或黑体
        plt.rcParams['font.sans-serif'] = ['Microsoft YaHei', 'SimHei', 'Arial Unicode MS', 'sans-serif']
        # 解决负号显示为方块的问题
        plt.rcParams['axes.unicode_minus'] = False
        
        layout = QVBoxLayout(self)
        
        # 1. 创建图表对象
        # tight_layout 自动调整布局防止标签重叠
        self.figure, self.ax = plt.subplots(figsize=(10, 6), tight_layout=True)
        self.canvas = FigureCanvas(self.figure)
        layout.addWidget(self.canvas)
        
        # 2. 准备数据
        models = [d['name'] for d in stats_data]
        ttfts = [d['ttft'] if d['ttft'] is not None else 0 for d in stats_data]
        totals = [d['total'] for d in stats_data]
        
        # 3. 绘制柱状图
        x = range(len(models))
        width = 0.35
        
        rects1 = self.ax.bar([i - width/2 for i in x], ttfts, width, label='首字耗时 (TTFT)', color='#3498db')
        rects2 = self.ax.bar([i + width/2 for i in x], totals, width, label='总执行耗时', color='#e74c3c')
        
        # 4. 添加装饰
        self.ax.set_ylabel('耗时 (秒)')
        self.ax.set_title('各模型响应速度对比分析')
        self.ax.set_xticks(x)
        self.ax.set_xticklabels(models, rotation=15, ha='right')
        self.ax.legend()
        
        # 在柱状图上方标注具体数值
        self._autolabel(rects1)
        self._autolabel(rects2)
        
        # 刷新画布
        self.canvas.draw()

    def _autolabel(self, rects):
        """在每个柱子上方显示数值"""
        for rect in rects:
            height = rect.get_height()
            self.ax.annotate(f'{height:.2f}s',
                            xy=(rect.get_x() + rect.get_width() / 2, height),
                            xytext=(0, 3),  # 3点纵向偏移
                            textcoords="offset points",
                            ha='center', va='bottom', fontsize=8)

