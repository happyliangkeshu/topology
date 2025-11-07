import pandas as pd
import numpy as np
import math


def split_dataframe_by_empty(df):
    """
    按照空列分割，然后按空行分割DataFrame
    空行或空列包含全都是空字符串的情况
    最终分割后的df不包含任何空行或空列
    """
    # 首先清理原DataFrame：移除空列和空行
    # df_cleaned = remove_empty_rows_cols(df)
    if df.empty:
        return []

    # 按空列分割
    df_res_list = []
    df_col_list = split_dataframe_by_empty_cols(df)

    for df_col in df_col_list:
        df_row_list = split_dataframe_by_empty_rows(df_col)
        df_res_list.extend(df_row_list)

    return df_res_list


def is_empty_value(val):
    """判断值是否为空"""
    if pd.isna(val):
        return True
    if isinstance(val, str) and str(val).strip() == "":
        return True
    return False


def is_empty_column(col):
    """判断列是否为空（全为NaN或空字符串）"""
    return col.apply(is_empty_value).all()


def is_empty_row(row):
    """判断行是否为空（全为NaN或空字符串）"""
    return row.apply(is_empty_value).all()


def strip_df(df):
    """ """

    if df.empty:
        return df

    col1_idx = None
    for i, col in enumerate(df.columns):
        if not is_empty_column(df[col]):
            col1_idx = i
            break
    if col1_idx is None:
        return df

    # 找到最后一个非空列
    col2_idx = None
    for i, col in enumerate(reversed(df.columns)):
        actual_idx = len(df.columns) - 1 - i
        if not is_empty_column(df[col]):
            col2_idx = actual_idx
            break
    # 提取非空列范围的DataFrame
    df_strip_col = df.iloc[:, col1_idx : col2_idx + 1]

    # 找到第一个非空行
    row1_idx = None
    # 找到第一个非空行
    row1_idx = None
    for i, (index, row) in enumerate(df_strip_col.iterrows()):
        if not is_empty_row(row):
            row1_idx = i
            break
    for i in range(len(df_strip_col) - 1, -1, -1):  # 逆序遍历行索引
        row = df_strip_col.iloc[i]
        if not is_empty_row(row):
            row2_idx = i
            break
    # 提取非空行范围的DataFrame
    df_strip_row = df_strip_col.iloc[row1_idx : row2_idx + 1, :]

    return df_strip_row


def split_dataframe_by_empty_cols(df):
    """按照空列索引分割DataFrame"""

    df = strip_df(df)
    if df.empty:
        return []
    # 找出空列（用于第一次分割）
    empty_col_mask = df.apply(is_empty_column)
    # print("empty_col_mask", empty_col_mask)
    empty_row_indices = df.columns[empty_col_mask]
    # print("empty_row_indices", empty_row_indices)

    # 如果没有空列，直接返回原DataFrame
    if len(empty_row_indices) == 0:
        return [df]

    df_list = []
    num = math.floor(len(empty_row_indices) / 2)
    split_row_idx = df.columns.get_loc(empty_row_indices[num])  # 获取列位置

    df1 = strip_df(df.iloc[:, 0:split_row_idx])
    df2 = strip_df(df.iloc[:, split_row_idx + 1 :])
    df_list.extend(split_dataframe_by_empty_cols(df1))
    df_list.extend(split_dataframe_by_empty_cols(df2))

    return df_list


def split_dataframe_by_empty_rows(df):
    """按照空行分割DataFrame"""

    df = strip_df(df)
    if df.empty:
        return []

    # 找出空行的布尔掩码
    empty_row_mask = df.apply(is_empty_row, axis=1)

    empty_row_indices = df.index[empty_row_mask]

    # 如果没有空行，直接返回原DataFrame
    if len(empty_row_indices) == 0:
        return [df]

    df_list = []
    num = math.floor(len(empty_row_indices) / 2)
    split_row_idx = df.index.get_loc(empty_row_indices[num])  # 获取行位置

    df1 = strip_df(df.iloc[0:split_row_idx, :])
    df2 = strip_df(df.iloc[split_row_idx + 1 :, :])
    df_list.extend(split_dataframe_by_empty_rows(df1))
    df_list.extend(split_dataframe_by_empty_rows(df2))

    return df_list


# 测试函数
def test_split_function():
    # 创建测试DataFrame

    df = pd.read_excel("15279.xlsx", sheet_name="DBF", index_col=None, header=None)

    print(f"形状: {df.shape}")
    # print(df)

    result = split_dataframe_by_empty(df)

    print(f"分割后得到 {len(result)} 个DataFrame:")
    for i, sub_df in enumerate(result):
        print(f"\n子DataFrame {i+1}:")
        print(sub_df)
        print(f"形状: {sub_df.shape}")


# 运行测试
if __name__ == "__main__":
    test_split_function()


def convress(df_netlist):

    # 将netlist改为1个 引脚 对1个网络名的形式

    df = pd.DataFrame()

    for index, row in df_netlist.iterrows():

        df_temp = pd.DataFrame()

        df_temp["pinNumber"] = row["pinNumberList"].split()

        df_temp["netName"] = row["netName"]

        df = pd.concat([df, df_temp], axis=0)

    return df


def df_deduplicate(df):

    # 相同网络的行合并
    df_netlistjuhe = (
        df.groupby("netName")["pinNumberList"].agg(lambda x: " ".join(x)).reset_index()
    )

    # 合并后引脚存在重复，将重复的引脚去除
    df_netlistjuhe["pinNumberList"] = df_netlistjuhe["pinNumberList"].apply(
        split_and_deduplicate
    )

    return df_netlistjuhe


def getvpxP7J9dict():

    df = pd.DataFrame()

    P_power = list("ABCCDEEFG")
    P_single = list("CABCDEFGE")
    P_odd = list("ABCCDEFFG")
    P_even = list("AABCDDEFG")
    J = list("ABCDEFGHI")

    P_list = list()
    J_list = list()

    for j in range(1, 4):
        P_list = P_list + [f"P0:{char}{j}" for char in P_power]
    for j in range(4, 7):
        P_list = P_list + [f"P0:{char}{j}" for char in P_single]

    P_list = P_list + [f"P0:{char}7" for char in P_odd]
    P_list = P_list + [f"P0:{char}8" for char in P_even]

    # print(P_list)

    for i in range(1, 7):
        for j in range(1, 17):
            if j % 2 == 1:
                P_list = P_list + [f"P{i}:{char}{j}" for char in P_odd]
            else:
                P_list = P_list + [f"P{i}:{char}{j}" for char in P_even]

    for j in range(1, 9):
        J_list = J_list + [f"J0.{char}{j}" for char in J]
    for i in range(1, 7):
        for j in range(1, 17):
            J_list = J_list + [f"J{i}.{char}{j}" for char in J]

    df["P7"] = P_list
    df["J9"] = J_list

    df1 = df.groupby("P7")["J9"].agg(lambda x: " ".join(x)).reset_index()

    vpxP7J9_dict = dict(zip(df1["P7"].tolist(), df1["J9"].tolist()))

    return vpxP7J9_dict, df1


def dfP7toJ9(dfP7, vpxP7J9_dict):

    dfJ9 = dfP7.copy()

    dfJ9["pinNumber1"] = dfJ9["pinNumber1"].apply(
        lambda s: (
            " ".join([vpxP7J9_dict[word] for word in s.split(" ")]) if ":" in s else s
        )
    )

    dfJ9["pinNumber2"] = dfJ9["pinNumber2"].apply(
        lambda s: (
            " ".join([vpxP7J9_dict[word] for word in s.split()]) if ":" in s else s
        )
    )

    dfJ9["refdes_pinNumber1"] = dfJ9[["refdes1", "pinNumber1"]].apply(
        add_prefix1, axis=1
    )

    dfJ9["refdes_pinNumber2"] = dfJ9[["refdes2", "pinNumber2"]].apply(
        add_prefix2, axis=1
    )

    dfJ9["pinNumberList"] = (
        dfJ9["refdes_pinNumber1"] + list(" ") + dfJ9["refdes_pinNumber2"]
    )

    return dfJ9


def add_prefix1(row):

    return " ".join(f"{row['refdes1']}{v}" for v in row["pinNumber1"].split())


def add_prefix2(row):

    return " ".join(f"{row['refdes2']}{v}" for v in row["pinNumber2"].split())
