import pandas as pd
import re
from datetime import datetime
from split_dataframe import (
    split_dataframe_by_empty_cols,
    split_dataframe_by_empty_rows,
    split_dataframe_by_empty,
    is_empty_row,
)


class HandleTopology:

    def __init__(self):
        self.inpath = ""
        self.ouhtath = ""
        self.GndName = "GND"

        # 位号
        self.refdesPrefix = "S"
        self.zfillnumber = 1

    def readExcel(self, log_file="error_log.txt"):

        df_tuopu = pd.DataFrame()
        try:
            excel_data = pd.read_excel(
                io=self.inpath,
                sheet_name=None,
                header=None,
                index_col=None,
                engine="openpyxl",
                dtype=str,
                keep_default_na=False,
            )

            # 记录成功信息
            log_message = f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] 成功读取Excel文件: {self.inpath} \n"
            with open(log_file, "a", encoding="utf-8") as f:
                f.write(log_message)

        except FileNotFoundError:

            error_msg = f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] 错误: 找不到文件 {self.inpath}\n"
            # 将错误信息写入日志文件
            with open(log_file, "a", encoding="utf-8") as f:
                f.write(error_msg)
            print(f"错误: 找不到文件 {self.inpath}")

            return {}, pd.DataFrame()

        except Exception as e:
            error_msg = (
                f"[{end_time.strftime('%Y-%m-%d %H:%M:%S')}] "
                f"UNEXPECTED_ERROR | "
                f"文件路径: {self.inpath} | "
                f"错误类型: {type(e).__name__} | "
                f"错误详情: {str(e)} | "
                f"请检查文件是否损坏或格式是否正确。\n"
            )
            with open(log_file, "a", encoding="utf-8") as f:
                f.write(error_msg)

            print(f"读取文件时发生错误: {str(e)}")

            return None, pd.DataFrame()

        if excel_data == None or excel_data == {}:
            return {}, pd.DataFrame()
        # 读取excel数据，第一列为行号，没有表头

        allModuleDf_list = list()

        for sheetName, OneSheetDf in excel_data.items():
            if "拓扑" in sheetName:

                OneSheetDf.columns = OneSheetDf.iloc[0]
                OneSheetDf = OneSheetDf.iloc[1:, :]
                df_tuopu = pd.concat([df_tuopu, OneSheetDf], axis=0)

            else:
                allModuleDf_list.append(OneSheetDf)

        print(f"成功读取Excel文件: {self.inpath}")
        print(f"拓扑关系的数据形状: {df_tuopu.shape}")
        print("\n前5行数据:")
        print(df_tuopu.head())
        print(df_tuopu.tail())

        print(f"第一个模块的数据形状: {allModuleDf_list[0].shape}")
        print("\n前5行数据:")
        print(allModuleDf_list[0].head())

        print(f"模块总数: {len(allModuleDf_list)}")

        # df_tuopu 去除空行，包含全为空字符串行 或 全为NaN行
        df_tuopu = df_tuopu[~df_tuopu.apply(is_empty_row, axis=1)]

        df_tuopu.index = range(len(df_tuopu))

        return allModuleDf_list, df_tuopu

    ###将excel数据转换
    ###最终输出字典
    ###   字典的key为 模块名称
    ###   字典的value为一个子字典，该字典的key为网络名，value为引脚列表

    def getNet2Pin(self, allModuleDf_list, df_tuopu):
        """
        处理所有模块数据函数。
        :param allModuleDf_list: 所有模块的DataFrame列表
        :param df_tuopu: 拓扑关系的DataFrame

        :return: 模块名称-网络名-引脚对字典，模块名称-引脚-网络名字典，拓扑关系的DataFrame

        """
        # 检查输入数据是否为空
        if allModuleDf_list == None or len(allModuleDf_list) == 0:
            print("模块数据表为空，请检查！")
            return {}, {}, pd.DataFrame()

        if df_tuopu is None or df_tuopu.empty:
            print("拓扑关系表为空，请检查！")
            return {}, {}, pd.DataFrame()

        ### 网络名-引脚对字典 初始化

        netpin_dict = dict()
        pinNet_dict = dict()

        ####遍历sheet
        for i in range(len(allModuleDf_list)):

            print(f"开始读取   {allModuleDf_list[i]}  的数据 ")
            OneSheetDf = allModuleDf_list[i]
            # OneSheetdfList = split_dataframe_by_empty(OneSheetDf)  # 每个sheet

            OneModuledfList = split_dataframe_by_empty_cols(OneSheetDf)

            a = 1
            b = 2






            ### 遍历第i个dataframe 因空格分解后的dataframe列表
            for j in range(0, len(OneModuledfList)):
                OneModule = OneModuledfList[j]
                moduleName = OneModuledfList[j].iat[0, 0]
                OneModule = OneModule[1:, :]
                OneModulePartList = split_dataframe_by_empty_rows(OneModule)

                for k in range(0, len(OneModulePartList)):

                    OneModulePart_df = OneModulePartList[k]

                    # 获取第j个dataframe，
                    # 此处的数据为LRMD的A腔或B腔或C腔数据，单腔的数据

                    # 设置第一行为列名
                    # 获取第一行第一列的值

                    # 获取第一行作为新的列名（去掉第一个元素）
                    print("index1  ", OneModulePart_df.index[0])

                    list1 = [OneModulePart_df.iat[0, 0]] * (
                        len(OneModulePart_df.columns) - 1
                    )
                    list2 = OneModulePart_df.iloc[
                        0, 1:
                    ].tolist()  # 获取第一行作为新的列名

                    new_column = [a + b for a, b in zip(list1, list2)]

                    new_row = OneModulePart_df.iloc[:, 0][1:].tolist()  # 获取第一列数据

                    OneModulePart_df = OneModulePart_df.iloc[1:, 1:]  # 设置新的列名

                    OneModulePart_df.columns = new_column
                    OneModulePart_df.index = new_row
                    # print(OneModulePart_df)

                    # 打印调试信息
                    print(f"Module Name: {moduleName}")
                    print(f"New Column Names: {new_column}")
                    print(f"New Row Values: {new_row}")
                    print(f"OneModulePart_df :{OneModulePart_df}")

                    moduleName_moduleEntity = (
                        df_tuopu.groupby("moduleName")["moduleEntity"]
                        .agg(lambda x: list(x))
                        .to_dict()
                    )
                    moduleName_slotNumber = (
                        df_tuopu.groupby("moduleName")["slotNumber"]
                        .agg(lambda x: list(x))
                        .to_dict()
                    )

                    moduleEntityList = moduleName_moduleEntity.get(moduleName)
                    slotNumberList = moduleName_slotNumber.get(moduleName)

                    # print(moduleEntityList)
                    # print(slotNumberList)
                    for i, (moduleEntity, slotNumber) in enumerate(
                        zip(moduleEntityList, slotNumberList)
                    ):
                        for col in OneModulePart_df.columns:
                            for idx in OneModulePart_df.index:

                                print("idx  ", idx, "  col  ", col)
                                print(type(OneModulePart_df.at[idx, col]))
                                print(OneModulePart_df.at[idx, col])

                                key_netName = (
                                    moduleEntity + OneModulePart_df.at[idx, col]
                                )

                                value_pin = (
                                    self.refdesPrefix
                                    + slotNumber.zfill(self.zfillnumber)
                                    + "."
                                    + f"{col}{idx}"
                                )

                                value_netName = key_netName
                                key_pin = value_pin

                            if key_netName in netpin_dict:
                                netpin_dict[key_netName] += f" {value_pin}"
                            else:
                                netpin_dict[key_netName] = ""
                                netpin_dict[key_netName] += f" {value_pin}"

                            if key_pin in pinNet_dict:
                                pinNet_dict[key_pin] += f" {value_netName}"
                            else:
                                pinNet_dict[key_pin] = ""
                                pinNet_dict[key_pin] += f" {value_netName}"
                                # 如果不在的话，建立空字符串
        return netpin_dict, pinNet_dict

    def CalTuopu(self, nehtindict, df_tuopu):
        """
        处理拓扑关系函数。

        :param1 nehtindict: 网络名-引脚对字典
        :param2 df_tuopu: 拓扑关系的DataFrame

        :return: 网络表的DataFrame
        """

        # 检查输入数据是否为空
        if df_tuopu == None or df_tuopu.empty:
            print("拓扑关系表为空，请检查！")
            return pd.DataFrame()
        if nehtindict == None or nehtindict == {}:
            print("网络名-引脚对字典为空，请检查！")
            return pd.DataFrame()

        slotNumber_moduleEntity_dict = (
            df_tuopu.groupby("slotNumber")["moduleEntity"]
            .agg(lambda x: x.iloc[0])
            .to_dict()
        )
        df_netlist = pd.DataFrame()

        for row_index, row_data in df_tuopu.iterrows():
            if row_data["mode"] != "":
                print("row_index ", row_index)
                print(
                    "mode  ",
                    row_data["mode"],
                    "  netName1  ",
                    row_data["netName1"],
                    "  netName2  ",
                    row_data["netName2"],
                )

            df_temp = pd.DataFrame()
            if row_data["mode"] == "1" or row_data["mode"] == "2":

                # 网络名为简写形式
                # 例如： ASAAC_GTH_R/T[6]_P/N[0:1]，需要将中括号中的内容分解，需要将斜杠内容分解，如有顿号也可分解
                # 注意分解之后为完整的网络名，可以直接通过 nehtindict字典找到引脚对

                # 两边都使用pattern1 模式分解的，就是1
                if row_data["mode"] == "1":
                    df_temp["netName1"] = self.parseNetname(row_data["netName1"])
                    df_temp["netName2"] = self.parseNetname(row_data["netName2"])
                elif row_data["mode"] == "2":
                    df_temp["netName1"] = self.findNetname(row_data["netName1"])
                    df_temp["netName2"] = self.findNetname(row_data["netName2"])

                df_temp["moduleEntity1"] = [
                    getModuleEntity(
                        row_data["moduleEntity1/slotNumber1"],
                        slotNumber_moduleEntity_dict,
                    )
                ] * len(df_temp)
                df_temp["moduleEntity2"] = [
                    getModuleEntity(
                        row_data["moduleEntity2/slotNumber2"],
                        slotNumber_moduleEntity_dict,
                    )
                ] * len(df_temp)

                netName1_lst = (df_temp["moduleEntity1"] + df_temp["netName1"]).tolist()
                netName2_lst = (df_temp["moduleEntity2"] + df_temp["netName2"]).tolist()

                df_temp["refdes_pinNumber1"] = get_values_from_dict(
                    netName1_lst, nehtindict
                )
                df_temp["refdes_pinNumber2"] = get_values_from_dict(
                    netName2_lst, nehtindict
                )

                df_temp["pinNumber1"] = [
                    s.split(".")[1] for s in df_temp["refdes_pinNumber1"]
                ]
                df_temp["pinNumber2"] = [
                    s.split(".")[1] for s in df_temp["refdes_pinNumber2"]
                ]

                df_temp["refdes1"] = df_temp["refdes_pinNumber1"][0].split(".")[0]
                df_temp["refdes2"] = df_temp["refdes_pinNumber2"][0].split(".")[0]

                df_temp["netName"] = (
                    df_temp["refdes1"] + df_temp["refdes2"] + "_" + df_temp["netName1"]
                )
                df_temp["pinNumberStr"] = (
                    df_temp["refdes_pinNumber1"] + " " + df_temp["refdes_pinNumber2"]
                )

            elif row_data["mode"] == "3":

                df_temp["netName"] = [row_data["netName"]]
                df_temp["refdes1"] = [row_data["refdes_pinNumber1"].split(".")[0]]
                df_temp["pinNumber1"] = [row_data["refdes_pinNumber1"].split(".")[1]]
                df_temp["refdes2"] = [row_data["refdes_pinNumber2"].split(".")[0]]
                df_temp["pinNumber2"] = [row_data["refdes_pinNumber2"].split(".")[1]]

                df_temp["netName1"] = [""]
                df_temp["netName2"] = [""]

                df_temp["refdes_pinNumber1"] = [row_data["refdes_pinNumber1"]]
                df_temp["refdes_pinNumber2"] = [row_data["refdes_pinNumber2"]]

                df_temp["pinNumberStr"] = [
                    row_data["refdes_pinNumber1"] + " " + row_data["refdes_pinNumber2"]
                ]

            df_netlist = pd.concat([df_netlist, df_temp], axis=0)

        df_netlist.index = range(1, len(df_netlist) + 1)
        return df_netlist


def get_values_from_dict(keys_list, data_dict):
    """
    根据列表中的键，从字典中获取对应的值。

    :param keys_list: 包含键的列表
    :param data_dict: 数据字典
    :return: 包含对应值的列表，如果键不存在则对应位置为 None
    """

    #   检查输入数据是否为空
    if keys_list == None or keys_list == []:
        print("键列表为空，请检查！")
        return []
    if data_dict == None or data_dict == {}:
        print("数据字典为空，请检查！")
        return []

    result = []
    for key in keys_list:
        # 使用字典的 get 方法，如果键不存在则返回 None
        value = data_dict.get(key)
        result.append(value)
    return result


def getModuleEntity(moduleEntity_slotNumber_str, slotNumber_moduleEntity_dict):
    """
    获取模块实体名称函数。

    :param1 slotNumber_moduleEntity_str: 槽位号或模块实体字符串
    :param2 slotNumber_moduleEntity_dict: 槽位号-模块实体字典
    :return: 模块实体名称，如果键不存在则对应位置为 ''
    """

    # 检查输入数据是否为空
    if moduleEntity_slotNumber_str == None or moduleEntity_slotNumber_str == "":
        print("槽位号或模块实体字符串为空，请检查！")
        return ""
    if slotNumber_moduleEntity_dict == None or slotNumber_moduleEntity_dict == {}:
        print("槽位号-模块实体字典为空，请检查！")
        return ""
    # 检查输入类型是否正确
    if isinstance(moduleEntity_slotNumber_str, str) == False:
        print("槽位号或模块实体字符串类型错误，请检查！")
        return ""
    if isinstance(slotNumber_moduleEntity_dict, dict) == False:
        print("槽位号-模块实体字典类型错误，请检查！")
        return ""

    moduleEntityList = []
    for moduleEntity in slotNumber_moduleEntity_dict.values():
        moduleEntityList.append(moduleEntity)

    if moduleEntity_slotNumber_str in moduleEntityList:
        return moduleEntity_slotNumber_str
    else:
        digits_only = re.sub(r"\D", "", moduleEntity_slotNumber_str)
        return slotNumber_moduleEntity_dict.get(digits_only, "")


def main():
    # 这里是你的主程序代码
    print("-----------------------START----------------------!")
    ht = HandleTopology()
    ht.inpath = "D:/my_python_work/15279.xlsx"
    ht.ouhtath = "D:/my_python_work/15279__out.xlsx"

    allModuleDf_list, df_tuopu = ht.readExcel()

    netpin_dict, pinNet_dict = ht.getNet2Pin(allModuleDf_list, df_tuopu)

    print(netpin_dict)

    print("---------------END---------------!")


if __name__ == "__main__":
    main()
