
import pandas as pd

class Net:
    """表示一个网络（Net）类"""
    
    def __init__(self, name, pin):
        self.name = name  
        self.pin = pin  
    
    def __str__(self):
        return f"Net(name='{self.name}', pin={self.pin})"
    
    def __repr__(self):
        return self.__str__()


class Diffpair:
    """表示差分对（Diffpair）类"""
    
    def __init__(self, netP=None, netN=None, name=''):
        self.netP = netP  # 正相信号网络
        self.netN = netN  # 负相信号网络
        self.name = name  # 差分对名称
        self.suppress_pin_str = ''
    
    def set_positive_net(self, net):
        """设置正相信号网络"""
        if isinstance(net, Net):
            self.netP = net
        else:
            raise TypeError("netP must be an instance of Net class")
    
    def set_negative_net(self, net):
        """设置负相信号网络"""
        if isinstance(net, Net):
            self.netN = net
        else:
            raise TypeError("netN must be an instance of Net class")
    
    def get_positive_net(self):
        """获取正相信号网络"""
        return self.netP
    
    def get_negative_net(self):
        """获取负相信号网络"""
        return self.netN
    
    def is_complete(self):
        """检查差分对是否完整（正负网络都已设置）"""
        if self.netP == None or self.netN == None:
            return False
        
        diffcount ,diffpostions = count_different_chars(self.netP.name,self.netN.name)
        if diffcount != 1:
            return False
        else:
            return True

    
    def __str__(self):
        return f"Diffpair(name='{self.name}', netP={self.netP}, netN={self.netN})"
    
    def __repr__(self):
        return self.__str__()

    def set_suppress_pin_str(self):
        if not self.is_complete():
            self.suppress_pin_str = ''
        
        pin1 = self.netP.pin
        pin2 = self.netN.pin
        pin1list = pin1.split(' ') 
        pin2list = pin2.split(' ')
        
        self.suppress_pin_str = ''
        
        for item1 in pin1list:
            refdes1 = item1.split('.')[0]
            pin_name1 = item1.split('.')[1]
            
            for item2 in pin2list:
                refdes2 = item2.split('.')[0]
                pin_name2 = item2.split('.')[1]
                if refdes1 == refdes2:
                    suppress_pin = f"{refdes1}.{pin_name1}/{pin_name2}"
                    self.suppress_pin_str = self.suppress_pin_str + ' ' + suppress_pin
                    continue
            

    

def extractDiffpair(filename):
    df = pd.read_excel(filename,sheet_name= '47601',dtype = str,keep_default_na = False)
    
    
    netPin_dict = dataframe_to_dict(df, key_col=0, value_col=1)
    
    print(" 条件遍历 - 只处理字符串类型的值:")

    diffpair_list = []
    for key, value in netPin_dict.items():

        s = key 
        
        for i in range(len(s)-1, -1, -1):
            if s[i] == '+' and(s[:i] + '-' +s[i+1:]) in netPin_dict:
                dp = Diffpair()
                netNname = s[:i] + '-' +s[i+1:]
                dp.set_positive_net(Net(name=s, pin=netPin_dict[s]))
                dp.set_negative_net(Net(name=netNname, pin=netPin_dict[ netNname]))
                dp.set_suppress_pin_str()
                dp.name = s[:i] + s[i+1:]
                diffpair_list.append(dp)

            elif s[i] == 'P' and (s[:i] + 'N' +s[i+1:] ) in netPin_dict:
                dp= Diffpair()
                netNname = s[:i] + 'N' +s[i+1:]
                dp.set_positive_net(Net(name=s, pin=netPin_dict[s]))
                dp.set_negative_net(Net(name=netNname, pin=netPin_dict[ netNname]))
                dp.set_suppress_pin_str()
                dp.name = s[:i] + s[i+1:]
                diffpair_list.append(dp)
    
    df_result = pd.DataFrame()
    dfnameLst = []
    pinStrLst = []
    netPLst = []
    netNLst = []
    
    for i in range(0,len(diffpair_list)):
        dfnameLst.append(diffpair_list[i].name)
        pinStrLst.append(diffpair_list[i].suppress_pin_str)
        netPLst.append(diffpair_list[i].netP.name)
        netNLst.append(diffpair_list[i].netN.name)
        
        
        
    df_result[0]= dfnameLst
    df_result[1] = pinStrLst
    df_result[2] = netPLst
    df_result[3] = netNLst
    
    df_result.to_excel('result.xlsx')
        
    return diffpair_list
    
def dataframe_to_dict(df, key_col=0, value_col=1):
    """
    将DataFrame的两列转换为字典
    
    参数:
    
    df: pandas DataFrame
    key_col: 作为字典key的列（默认为第0列）
    value_col: 作为字典value的列（默认为第1列）
    """
    if isinstance(key_col, int):
        key_series = df.iloc[:, key_col]
    else:
        key_series = df[key_col]
        
    if isinstance(value_col, int):
        value_series = df.iloc[:, value_col]
    else:
        value_series = df[value_col]
    
    result_dict = dict(zip(key_series, value_series))
    
    return result_dict

def count_different_chars(str1, str2):
    """
    计算两个相同长度字符串中不同字符的个数
    返回不同字符的数量和详细位置信息
    """
    if len(str1) != len(str2):
        raise ValueError(f"字符串长度不相同: {len(str1)} vs {len(str2)}")
    
    diff_count = 0
    diff_positions = []
    
    print(f"比较字符串: '{str1}' 和 '{str2}'")
    print("-" * 50)
    
    # 逐字符比较并记录不同位置
    for i, (c1, c2) in enumerate(zip(str1, str2)):
        if c1 != c2:
            diff_count += 1
            diff_positions.append(i)
            print(f"位置 {i:2d}: '{c1}' vs '{c2}' - 不同")
        else:
            print(f"位置 {i:2d}: '{c1}' vs '{c2}' - 相同")
    
    print(f"\n结果:")
    print(f"  总长度: {len(str1)}")
    print(f"  不同字符数量: {diff_count}")
    print(f"  相同字符数量: {len(str1) - diff_count}")
    print(f"  相似度: {(len(str1) - diff_count) / len(str1) * 100:.2f}%")
    
    if diff_positions:
        print(f"  不同位置: {diff_positions}")
    else:
        print("  两个字符串完全相同!")
    
    return diff_count, diff_positions
    
    
if __name__ == "__main__":
    
    l = extractDiffpair(filename = 'D:/my_python_work/netlist.xlsx')
    #print(l)