# Filename: parsForwardSlash.py

import re


def parseForwardSlash(netNameAbbreviations):

    """
    分解带有前斜杠的字符串
    :param netNameAbbreviations: 参数为一个字符串网络名缩写，缩写中可以包含多个前斜杠
    :return: 列表形式的所有可能的网络名
    例如：输入 'MMA/B/C/D333333P/N'，返回 []
    例如：输入 'sssssA/////D333333'，返回 ['sssssAD333333',]
    例如：输入 'A//B/C'，返回 ['A', 'B', 'C']
    """
    
    # 输入错误检查
    if netNameAbbreviations == '' or netNameAbbreviations== None:
        return []
    
    if '/' not in netNameAbbreviations:
        return [netNameAbbreviations]
    
    if '//' in netNameAbbreviations:
        netNameAbbreviations =re.sub(r'/+','/',netNameAbbreviations)
        
    if netNameAbbreviations[0] == '/':
        netNameAbbreviations  = netNameAbbreviations[1:]
    
    if netNameAbbreviations[-1] == '/':
        netNameAbbreviations = netNameAbbreviations[:-1]
    

    
    
    
    result = []

    """ 
    for spiltedStr in [netNameAbbreviations]:
        for i in range(len(spiltedStr)):
            if spiltedStr[i] == '/':
                s1 = spiltedStr[:i]+spiltedStr[i+2:]
                s2 = spiltedStr[:i-1] +spiltedStr[i+1:]
                result.extend(parseForwardSlash(s1))
                result.extend(parseForwardSlash(s2))
                return result 
                """
    # 递归处理每个斜杠
    
    j = 0
    n = len(netNameAbbreviations)
    lst = []
    cur1 = 0
    cur2 = 0
    for i in range(0,n):
        if netNameAbbreviations[i] == '/':
            cur1= i -1  # /前一个字符位置
            j = i + 2   # /后2个字符位置
            cur2 = i + 1# /后一个字符位置
            
            while j < n and netNameAbbreviations[j] == '/':
                cur2 = j + 1
                j = j + 2
            #字符位置以元祖的形式存入列表
            lst.append( (cur1,cur2) )
            
    for l1 in lst:
        
        cur1 = l1[0]  #/前一个字符位置
        cur2 = l1[1]  #/后一个字符位置
        curstr = netNameAbbreviations[cur1 : cur2+1]# 包含/的字符串
        curstr = re.sub(r'/+','',curstr)  #去掉/，得到中间的字符串 
        for ll in curstr:
            s = netNameAbbreviations[:cur1] + ll + netNameAbbreviations[cur2+1:]
            result.extend(parseForwardSlash(s))       
        return result
    
    return result

if __name__ == "__main__":
    
    netNameAbbreviation = '//////MMA/B/C/D/345/678P/N/////'
    
    
    print(parseForwardSlash(netNameAbbreviation))


def parseSquareBrackets(netName):  
    
    netName = netName     
    if netName == '' or netName == None:
        return []
        
    if '[' or ']' not in netName:
        return [netName]


    result = []
    
    
    dg_start = 0
    dg_end = 0
    mm =''
    lst = []
    t_start = 0
    t_end = 0
    lla = ''

    for sr in [netName]:
        # 获取中括号的位置
        for i in range(len(sr)):
            if sr[i] == '[':
                dg_start = i
            elif sr[i] == ']':
                dg_end = i
                break
    #print(dg_start,dg_end)
            
    ### 中括号中的字符串内容
    kh_str = netName[dg_start+1:dg_end]
    


    flag = ''
    numzfill = 1

    if  ':' not in kh_str:
        if kh_str.isdigit():
            flag = 'oneDigit'
            t_start,t_end = int(kh_str),int(kh_str)
        else:
            flag = 'ABCDEFG'
            t_start,t_end = 0, len(kh_str)     
    else :
        if kh_str.replace(':','').isdigit():
            flag = '001:100'
            numzfill = len( kh_str.split(':')[0] )
            t_start,t_end = map(int, kh_str.split(':'))
        else:
            flag = 'A:Z'
            t_start,t_end = map(ord, kh_str.split(':'))
            AZflag = True

    if flag == '':
        return []
    
    for i in range(t_start,t_end+1):
        if flag == 'A:Z':
            temp = chr(i)
        elif flag == 'ABCDEFG':
            temp =  kh_str[i]
        else:
            temp = str(i).zfill(numzfill)
        gg = netName[ : dg_start] + temp + netName[dg_end+1 :]
        
        result.extend(parseSquareBrackets(gg))
    return result


            
def parseNetname(netNameAbbreviation):

    if netNameAbbreviation == '' or netNameAbbreviation == None:
        return ''
    
    # if '、' in s:
    #     parts = s.split('、')
    #     result = []
    #     lsts = []

    #     for part in parts:
    #         result.extend(self.expand_pattern1(part))
    #     return result

    result = []
    lst = []
    

    netNameList = parseSquareBrackets(netNameAbbreviation)
    
    
    for lm in netNameList:
        result.extend(parseForwardSlash(lm))
    return result

def findNetname( s , net2pin_dict2):

    result = []
    #print('s   ',s)
    """ 
    if '、' in s:
        parts = s.split('、')
        result = []
        lsts = []
        for part in parts:
            result.extend( self.expand_pattern2(part,net2pin_dict2 )  ) 

        return result """
    


    lsts = parseForwardSlash(s)
    


    for ss in lsts:
            
        
        if ss[-2] == '_':

            s1 = ss[:-1] + "T" + ss[-1:]
            #print('sssssssssssssss1    ',s1)
            s2 = ss[:-1] + "R" + ss[-1:]
            
            lst1 = [key for key in net2pin_dict2.keys() if s1 in str(key)]
            #print(lst1)
            lst2 = [key for key in net2pin_dict2.keys() if s2 in str(key)]

            #print(sorted(lst1+lst2))
            result.extend(lst1+lst2)
            
        else:
            ss  = ss + '_'
            lst = [key for key in net2pin_dict2.keys() if ss in str(key)]

            #print(sorted(lst))
            result.extend(lst )
            #return [key for key in net2pin_dict2.keys() if ss in str(key)]
    #print(result)
    #result = sorted(result, key=self.sort_key)
    
    return result


def find_prefix_items(data_dict,prefix):
    return {k:v for k ,v in data_dict.items() if k.startswith(prefix)}


def sumStr(self,strList):

    #print(strList)
    mdict = dict()
    for i in range(0,len(strList[0]) ):
        temp = dict()
        for s in strList:
            
            temp [ s[i] ] = i
        mdict[i] = temp

    newStr = ''

    numlist = []
    minNum = 0
    maxNum = 0
    for i in range(0,len(strList[0]) ):
        dicti = mdict[i]
        tempStr = ''
        for key in dicti.keys():
            tempStr = tempStr + key

        if len(tempStr) == 1:
            newStr = newStr + tempStr
        elif not tempStr[0].isdigit():
            newStr = newStr + tempStr[0] + '/' + tempStr[1]
        elif tempStr[0].isdigit():
            minNum = min(tempStr)
            maxNum = max(tempStr)
            newStr = newStr + '['+ minNum + ':' + maxNum + ']'
            
        else:
            print('Error     Error')

    return newStr