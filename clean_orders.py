# 第一步：读取脏数据 CSV 文件
# 第二步: 给每个字段写清洗函数，输入原始文本，输出干净的值或None(代表不能用)

# -*- coding: utf-8 -*-
'''清洗raw_orders.csv-> clean_orders.csv,并输出品类汇总category_summary.csv'''
import csv
from datetime import datetime
RAW_FILE="raw_orders.csv"
CLEAN_FILE="clean_orders.csv"
SUMMARY_FILE="category_summary.csv"

FIELDS=["order_id","user_id","product_name","category","quantity","price","amount","order_date","city"]



#定义清洗函数(去空格的函数易漏)
def clean_text(value):
    '''去掉首尾空白（含全角空格）,None转成空串'''
    if value is None:
        return ""
    return value.replace('\u3000','').strip()


def  to_quantity(value):
    '''将数量转成整数,1-100之外返回None'''
    text=clean_text(value)
    if text=="":
        return None
    try:
        number=int(float(text))
    except ValueError:
        return None
    if number<1 or number>100:
        return None
    return number


def to_price(value):
    '''去掉'元','￥',','后转成float,必须大于0'''
    text=clean_text(value).replace('元','').replace('￥','').replace(',','')
    if text=="":
        return None
    try:
        number=float(text)
    except ValueError:
        return None
    if number<=0:
        return None
    return number


def to_date(value):
    '''把2026-10-01/2026/10/01/2026.10.01统一成2026-10-01'''
    text=clean_text(value)
    if text=="":
        return None
    for fmt in ("%Y-%m-%d","%Y/%m/%d","%Y.%m.%d"):
        try:
            return datetime.strptime(text,fmt).strftime("%Y-%m-%d")
        except ValueError:
            continue
    return None  
  
# d=strptime(日期字符串,本身格式) -> xxxx-xx-xx 00:00:00  日期对象
#若再 d.strftime()-> xxxx-xx-xx 日期字符串(无时间)


def main():
    kept=[]
    dropped={'订单号缺失':0,'数量非法':0,'价格非法':0,'日期非法':0,'订单号重复':0}
    seen=set() 
    total=0
    #set集合 的特点
    # （适合去重、判断是否元素存在）
    #  元素唯一：重复值会自动合并。
    #  无序：不能用下标访问，比如 items[0] 不行；也不要依赖遍历顺序。
    #  元素必须可哈希：数字、字符串、元组通常可以；列表、字典不能放进集合。
    
    with open(RAW_FILE,"r",encoding='utf-8-sig',newline='') as f:
        reader=csv.DictReader(f)
        for row in reader:
            total+=1

            order_id=clean_text(row["order_id"])
            if order_id=="":
                dropped['订单号缺失']+=1
                continue
            if order_id in seen:
                dropped['订单号重复']+=1
                continue

            quantity=to_quantity(row["quantity"])
            if quantity is None:
                dropped['数量非法']+=1
                continue

            price=to_price(row["price"])
            if price is None:
                dropped['价格非法']+=1
                continue

            order_date=to_date(row["order_date"])
            if order_date is None:
                dropped['日期非法']+=1
                continue

            seen.add(order_id)

            kept.append({
              "order_id":order_id,
              "user_id":clean_text(row["user_id"]),
              "product_name":clean_text(row["product_name"]),
              "category":clean_text(row["category"]),
              "quantity":quantity,
              "price":"%.2f" % price,
              "amount":"%.2f" % (quantity*price),
              "order_date":order_date,
              "city":clean_text(row["city"])or"未知"

              #city清理后是 ""：空字符串在 Python 中是假值，
              # 结果就用 "未知"。
            })

    kept.sort(key=lambda x:x["order_id"])  #按订单号值升序排序

    #kept.sort(key=lambda x: x["order_id"], reverse=True)
    #sort原地排序        默认false是升序，true是降序 
    # 
    #【】排序时，sort() 会把每条记录依次交给 key 指定的函数
    # 这里 key 的要求是：
    #   必须是一个函数，而不是某条记录的值；
    #   该函数接收一个列表元素，返回用于比较的值；
    #   返回的值之间要能比较大小，比如数字、字符串。

    with open(CLEAN_FILE,"w",encoding='utf-8-sig',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=FIELDS) #fieldnames是列名，表示表头顺序
        writer.writeheader()
        writer.writerows(kept)

    summary={} #是空的字典，啥也没有！
    for row in kept:
        cate=row["category"]
        item=summary.setdefault(cate,{"订单数":0,"销售额":0.0,"用户":set()})

        #summary.get(key,默认值)：找不到就返回给item 默认值，找到返回key对应的值
        # ，不把key写入字典
        #summary.setdefault(key,默认值)：找不到就返回给item 默认值，自动把key写入字典
        #就是和.key()差不多

        item['订单数']+=1
        item['销售额']+=float(row["amount"])
        item['用户'].add(row["user_id"])

    with open(SUMMARY_FILE,"w",encoding="utf-8-sig",newline="")as f:
        writer=csv.writer(f)
        writer.writerow(["品类","订单数","销售额","客单价","购买用户数"])
        for cate in sorted(summary,key=lambda k:-summary[k]["销售额"]):

            #列表.sort(key=lambda k:)->这里的k指的是列表的每个元素
            #sorted(字典,key=lambda k:-summary[k]["销售额"])->这里的k是字典的每个键,
            #而这里的lamba就是排序规则函数：根据字典销售额排序，销售额越大，规则上越小，排在第一
            #就是降序排序嘛，也能reverse=True。

            item=summary[cate] #item就是summary的每个计数字典
            writer.writerow([
                cate,
                item["订单数"],
                "%.2f"% item["销售额"],
                "%.2f"% (item["销售额"]/item["订单数"]),
                len(item["用户"])
            ])

    print("读入%d行,保留%d行,丢弃%d行" % (total,len(kept),total-len(kept)))
    for reason,count in dropped.items():
        #字典.items():返回每一组键+值！否则for_ in 字典：则只会遍历键！

        print("丢弃--%s: %d行" %(reason,count))
    print("已写入%s 和 %s" %(CLEAN_FILE,SUMMARY_FILE))


if __name__=="__main__":
    main()


#__name__直接运行时，值为"__main__" 
#
# 如果写 import clean_orders ：
#     那么在 clean_orders.py 里面，
#     __name__ 的值是模块名 "clean_orders"，
#    不是 "__main__"。
#    因此条件不成立，main() 不会自动运行。
#    这样导入者可以使用文件里的函数，
#    而不会意外启动整个清洗流程。   


          

