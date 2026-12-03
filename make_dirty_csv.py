# -*-coding: utf-8 -*-
'''生成一份“脏”CSV文件，用于测试数据清洗功能'''
import csv
import random
from datetime import date,timedelta

random.seed(42)

PRODUCTS=[ 
    ("机械键盘", "外设", 299.00), ("无线鼠标", "外设", 89.00),
    ("显示器支架", "外设", 159.00), ("手写板", "外设", 459.00),
    ("笔记本电脑", "电脑", 4999.00), ("平板电脑", "电脑", 2299.00),
    ("移动硬盘", "存储", 459.00), ("U盘", "存储", 59.00),
    ("内存条", "存储", 329.00), ("机械硬盘", "存储", 389.00),
    ("路由器", "网络", 199.00), ("交换机", "网络", 359.00),
    ("网线", "网络", 19.90), ("打印机", "办公", 899.00),
    ("投影仪", "办公", 2599.00), ("碎纸机", "办公", 399.00),
    ("耳机", "音频", 199.00), ("音箱", "音频", 349.00),
    ("麦克风", "音频", 259.00), ("摄像头", "影音", 299.00),]
CITIES=["无锡","苏州","常州","南京","上海",""]
DATE_STYLES=['%Y-%m-%d','%Y/%m/%d','%Y.%m.%d']

rows=[]
start=date(2026,9,1)
for i in range(1,201):
    order_id='A%04d' %i
    name,cat,price=random.choice(PRODUCTS) 
    d=start+timedelta(days=random.randint(0,60))
    day=d.strftime(random.choice(DATE_STYLES))  #将日期格式化为不同的字符串

    qty=random.randint(1,5)
    p='%.2f' %price
    city=random.choice(CITIES)

# 故意制造各种脏数据
    if i%17==0:
        qty=''  # 数量缺失
    if i%23==0:
        qty='-1' # 数量为负
    if i%19==0:
        p='%.2f元' %price  # 价格带单位
    if i%29==0:
        day=''    # 日期缺失
    if i%31==0:
        city=' 无锡 '  # 城市前后有空格
    if i%13==0:
        cat=" "+cat+" " # 类别前后有空格
    if i%37==0:
       qty='0'        # 数量为0
    if i%41==0:
        p='暂无报价' # 价格为文字
    if i%43==0:
        order_id="" # 订单号缺失


    rows.append({
        "order_id":order_id,
        "user_id":"U%3d"%random.randint(1,20),
        "product_name":name,
        "category":cat,
        "quantity":str(qty),
        "price":p,
        "order_date":day,
        "city":city
    })

#制造8条重复数据
for k in range(8):
    rows.append(dict(rows[k]))

# 【将数据写入 CSV 文件!】

with open("raw_orders.csv","w",newline="",encoding="utf-8-sig") as f:
    writer=csv.DictWriter(f,fieldnames=rows[0].keys())
    writer.writeheader()
    writer.writerows(rows)

print("已生成raw_orders.csv文件，包含%d条订单数据" %len(rows))    


#rows[0] 的字段名 → CSV 表头
#rows 中每个字典 → CSV 的一行数据
'''newline="" ：不要让windows再转换换行符了，csv会自己换行
   .keys() 方法返回字典的所有键名，作为 CSV 的表头
   fieldnames 参数指定 CSV 的列名顺序(列名)
   writeheader():把 fieldnames 中的字段名写成 CSV 第一行，也就是表头。
   writerows():根据列字段来填值（数据）
'''