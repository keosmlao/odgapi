import matplotlib.pyplot as plt
import numpy as np

# ข้อมูล
categories = ['A', 'B', 'C', 'D', 'E', 'F']
values = [10, 15, 20, 25, 30, 35]
lines = [
    [8, 12, 18, 22, 28, 32],
    [9, 14, 19, 23, 29, 34],
    [7, 13, 17, 21, 27, 31],
    [6, 10, 15, 20, 25, 30],
    [11, 16, 21, 26, 33, 38],
    [5, 8, 14, 19, 24, 29]
]

# การตั้งค่าขนาดกราฟ
x = np.arange(len(categories))
width = 0.35

# สร้าง Bar Chart
fig, ax = plt.subplots(figsize=(10, 6))
bars = ax.bar(x, values, width, label='Bars', color='skyblue')

# สร้างเส้น Line
for i, line_data in enumerate(lines):
    ax.plot(x, line_data, marker='o', label=f'Line {i+1}')

# การตั้งค่าแกนและคำอธิบาย
ax.set_xlabel('Categories')
ax.set_ylabel('Values')
ax.set_title('Bar Chart with 6 Lines')
ax.set_xticks(x)
ax.set_xticklabels(categories)
ax.legend()

# แสดงกราฟ
plt.tight_layout()
plt.show()
