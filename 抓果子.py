#"玩家PK电脑"模式-NO;“玩家PK玩家模式”——YES
import random

def to_binary(num):
    return bin(num)[2:]

def binary_addition_strings(*bins):
    # 确保所有输入的二进制数的长度一致
    max_len = max(len(bin_str) for bin_str in bins)  # 找出最长的长度
    bins = [bin_str.zfill(max_len) for bin_str in bins]  # 补齐短的二进制数

    result = []

    # 从左到右逐位相加
    for i in range(max_len):
        column_sum = sum(int(bin_str[i]) for bin_str in bins)  # 逐位加和
        result.append(str(column_sum))

    # 返回逐位加法的结果
    return ''.join(result)

def print_game_state(piles):
    """打印当前果子堆的状态"""
    print("当前果子堆：")
    num = []  # 初始化num为一个空列表来存储每个堆的二进制表示
    for i, pile in enumerate(piles):
        print(f"堆{i + 1}: {pile}个果子，二进制为", to_binary(pile))
        num.append(to_binary(pile))  # 直接将二进制字符串添加到num列表中
    bins = num  # 由于num已经是二进制字符串列表，这里可以直接使用
    print("当前总二进制数位：", binary_addition_strings(*bins))
    print()

def user_choice(piles, player_name):
    """用户选择果子堆和果子数量"""
    while True:
        try:
            pile_num = int(input(f"{player_name}选择果子堆（1-{len(piles)}）：")) - 1
            if pile_num < 0 or pile_num >= len(piles) or piles[pile_num] == 0:
                print("选择的堆无效，请重新选择。")
                continue
            max_take = piles[pile_num]
            take_num = int(input(f"{player_name}选择从堆{pile_num + 1}中拿走（1-{max_take}）个果子："))
            if take_num < 1 or take_num > max_take:
                print(f"输入无效，请选择1到{max_take}之间的数字。")
                continue
            piles[pile_num] -= take_num
            break
        except ValueError:
            print("输入无效，请输入正确的数字。")

def calculate_nim_sum(piles):
    """计算 Nim 和"""
    nim_sum = 0
    for pile in piles:
        nim_sum ^= pile  # 按位异或
    return nim_sum

def optimal_move(piles):
    """根据 Nim 游戏策略给出行动建议"""
    nim_sum = calculate_nim_sum(piles)

    if nim_sum == 0:
        print("当前局面是劣势局面，无法避免失败。")
        return None  # 如果 Nim 和为 0，无法给出有利建议

    for i, pile in enumerate(piles):
        target = pile ^ nim_sum  # 找到将当前堆的果子数量变为目标值的操作
        if target < pile:  # 只有当目标数小于当前数时，才是有效的动作
            return (i, pile - target)  # 返回选择堆和要拿走的果子数

    return None  # 如果找不到合适的操作（理论上不应该发生）

def game():
    """游戏主逻辑"""
    # 选择游戏模式
    mode = input("请选择游戏模式（1: 玩家PK玩家, 2: 玩家PK电脑）：")
    while mode not in ["1", "2"]:
        print("无效输入，请重新选择模式。")
        mode = input("请选择游戏模式（1: 玩家PK玩家, 2: 玩家PK电脑）：")

    n = int(input("请输入果子的总数n："))
    m = int(input("请输入果子堆的数量m："))

    piles = []
    # 玩家PK玩家模式，允许用户自定义每堆的果子数量
    if mode == "1":
        for i in range(m):
            pile = int(input(f"请输入第{i + 1}堆的果子数量："))
            piles.append(pile)
    else:
        # 初始化果子堆
        for _ in range(m):
            pile = random.randint(1, n // m + 1)  # 随机果子堆数量
            piles.append(pile)
            n -= pile
        if n > 0:
            piles[0] += n  # 剩余果子放入第一堆

    # 打印初始果子堆
    print_game_state(piles)

    # 确定先手
    if mode == "1":
        print("玩家1先手。")
        turn = "user1"
    else:
        print("玩家先手。")
        turn = "user1"

    # 游戏进行
    while any(pile > 0 for pile in piles):  # 游戏进行，直到所有堆都没有果子
        if turn == "user1":
            print("轮到玩家1！")
            optimal = optimal_move(piles)
            if optimal:
                pile_idx, take_num = optimal
                print(f"行动建议：拿堆{pile_idx + 1}中的{take_num}个果子")
            else:
                print("当前局面没有优势策略，玩家需自行决定。")
            user_choice(piles, "玩家1")  # 让玩家1总是进行选择，无论是否有建议
            # 判断是否胜利的逻辑保持不变
            turn = "user2"

        elif turn == "user2":
            if mode == "2":
                print("轮到电脑！")
                optimal = optimal_move(piles)
                if optimal:
                    pile_idx, take_num = optimal
                else:
                    # 随机策略
                    non_empty_piles = [i for i, p in enumerate(piles) if p > 0]
                    pile_idx = random.choice(non_empty_piles)
                    take_num = random.randint(1, piles[pile_idx])
                
                print(f"电脑选择了从堆{pile_idx + 1}中拿走{take_num}个果子")
                piles[pile_idx] -= take_num
                
                if all(pile == 0 for pile in piles):
                    print("电脑赢得了比赛！")
                    break
                turn = "user1"
            else:
                print("轮到玩家2！")
                optimal = optimal_move(piles)
                if optimal:
                    pile_idx, take_num = optimal
                    print(f"行动建议：拿堆{pile_idx + 1}中的{take_num}个果子")
                else:
                    print("当前局面没有优势策略，玩家需自行决定。")
                user_choice(piles, "玩家2")  # 让玩家2总是进行选择，无论是否有建议
                
                # 判断是否胜利
                if all(pile == 0 for pile in piles):
                    print("玩家2赢得了比赛！")
                    break
                turn = "user1"

        # 打印当前状态
        print_game_state(piles)

if __name__ == "__main__":
    game()
