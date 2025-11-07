import pandas as pd
import os
from openpyxl import Workbook
from openpyxl.styles import Border, Side
from openpyxl.utils import get_column_letter

class PrintDataFrame:
    def __init__(self,outpath):
        self.outpath = outpath


def adjust_column_width(self,writer):

    workbook = writer.book  
    
    for worksheet in writer.sheets.values():
        
        for column in worksheet.columns:  
        
            #print(column[0])
            max_length = 0  
            #column = column[0].column  # 获取列字母

            #print(column)
            for cell in column:
                self.set_cell_border(cell)
                try:  
                    if len(str(cell.value)) > max_length:  
                        max_length = len(str(cell.value))  
                except:  
                    pass  
            # 增加一些额外的空间，这里设置为1（可以根据需要调整）  
            adjusted_width = (max_length + 1) * 1.2  
            # 设置列宽，openpyxl中的列宽单位是字符宽度的1/256  
            worksheet.column_dimensions[get_column_letter(column[0].column)].width = adjusted_width  
        # 保存工作簿  
    workbook.save(self.outpath)

def PrintExcel(self, df, sheetName ):
            
    # 分组字符串

    
    if not os.path.exists(self.outpath):
        wb = Workbook()
        wb.save(self.outpath)

    

    # 将DataFrame写入Excel文件的特定sheet  
    # 如果文件不存在，它将被创建；如果文件已存在且sheet名已存在，则数据将被追加到该sheet
    
    with pd.ExcelWriter(self.outpath, mode='a',if_sheet_exists = 'replace',engine='openpyxl') as writer:
        df.to_excel(writer, sheet_name=sheetName , index=True)

    # index=False表示不输出行索引  
    # 注意：在'mode'参数中，'a'表示追加模式，'if_sheet_exists'参数控制当sheet已存在时的行为  
    # 'overlay'表示覆盖现有数据，'new'表示创建新sheet，'replace'表示替换整个sheet

    
    self.adjust_column_width(writer)

def split_and_deduplicate(self,s):
    
    substrings = str(s).split(' ')
    unique_substrings = list(set(substrings))

    
    return  ' '.join(sorted(unique_substrings))




# 定义一个函数来设置单元格的边框  
def set_cell_border(self,cell):
    
    thin_border = Border(left=Side(border_style='thin'),  
                            right=Side(border_style='thin'),  
                            top=Side(border_style='thin'),  
                            bottom=Side(border_style='thin')  
                            )  # 黑色边框  
    cell.border = thin_border  
    
# 遍历工作表中的所有单元格并设置边框  
#for row in ws.iter_rows():  
    #for cell in row:  
        #set_cell_border(cell)  
    
# 保存工作簿  
#wb.save('example_with_borders.xlsx')