import streamlit as st
import pandas as pd


st.set_page_config(
    page_title="배낭 알고리즘 비교하기",
    layout="wide"
)


st.markdown("""
<div style="text-align:center; padding:20px;">
    <h1 style="color: #fff;">배낭 알고리즘 비교하기</h1>
    <h2 style="color:#6fd07e;">학습 목표</h2>
    <p style="color:#ececec; max-width:700px; margin:auto; font-weight:bold;">
        <strong>동적계획법(DP):</strong> 문제를 작은 부분으로 나누고, 이전 결과를 저장하여 중복 계산을 줄이는 최적화 기법.<br>
        <strong>그리디 알고리즘:</strong> 매 순간 최선의 선택을 통해 빠르게 해를 찾지만 항상 최적해를 보장하지는 않음.<br>
        <strong>백트래킹:</strong> 모든 경우를 탐색하며 조건에 맞지 않으면 즉시 탐색을 중단하고 효율적으로 해를 찾는 방법.
    </p>
</div>
""", unsafe_allow_html=True)

st.markdown("---")


st.sidebar.header(" 배낭 및 물건 입력")


knapsack_capacity = st.sidebar.number_input(
    "배낭 용량을 입력하세요", 
    min_value=1
)


weights_input = st.sidebar.text_input(
    "물건 무게를 쉼표로 구분하여 입력하세요"
)


values_input = st.sidebar.text_input(
    "물건 가치를 쉼표로 구분하여 입력하세요"
)


weights_list = [int(x) for x in weights_input.split(",") if x.strip()]
values_list = [int(x) for x in values_input.split(",") if x.strip()]

num_items = len(weights_list)


st.markdown("물건 선택")

if "selected_items" not in st.session_state:
    st.session_state.selected_items = []

selected_items = st.session_state.selected_items


columns_for_buttons = st.columns(num_items)


i = 0
while i < num_items:
    col = columns_for_buttons[i]  
    button_label = f"물건 {i+1}\n무게:{weights_list[i]}\n가치:{values_list[i]}"

    if i in selected_items:
        button_label += " 선택됨"

    
    if col.button(button_label):
        if i in selected_items:
            
            selected_items.remove(i)
        else:
           
            current_total_weight = sum(weights_list[j] for j in selected_items)
            if current_total_weight + weights_list[i] > knapsack_capacity:
                st.warning("배낭 용량 초과!")
            else:
                selected_items.append(i)

        
        st.session_state.selected_items = selected_items

    i += 1  

total_weight = sum(weights_list[i] for i in selected_items)
total_value = sum(values_list[i] for i in selected_items)
st.info(f"현재 배낭 상태 → 총 무게: {total_weight} / {knapsack_capacity}, 총 가치: {total_value}")


if st.button("알고리즘 비교하기"):


    dp_table = [[0] * (knapsack_capacity + 1) for _ in range(num_items + 1)]
    dp_steps = []

    for item_index in range(1, num_items + 1):
        for capacity in range(knapsack_capacity + 1):
            if weights_list[item_index - 1] <= capacity:
                dp_table[item_index][capacity] = max(
                    values_list[item_index - 1] + dp_table[item_index - 1][capacity - weights_list[item_index - 1]],
                    dp_table[item_index - 1][capacity]
                )
            else:
                dp_table[item_index][capacity] = dp_table[item_index - 1][capacity]

            dp_steps.append(
                f"아이템:{item_index}, 용량:{capacity}, 최대 가치:{dp_table[item_index][capacity]}"
            )

    dp_total_value = dp_table[num_items][knapsack_capacity]

  
    items_with_ratio = sorted(
        zip(weights_list, values_list),
        key=lambda x: x[1] / x[0],
        reverse=True
    )

    greedy_total_weight = 0
    greedy_total_value = 0
    greedy_steps = []

    for idx in range(len(items_with_ratio)):
        weight, value = items_with_ratio[idx]
        greedy_steps.append(f"물건 {idx+1} (무게:{weight}, 가치:{value}) 확인")
        if greedy_total_weight + weight <= knapsack_capacity:
            greedy_total_weight += weight
            greedy_total_value += value
            greedy_steps.append(f"-> 선택! 현재 총 무게: {greedy_total_weight}, 총 가치: {greedy_total_value}")
        else:
            greedy_steps.append("-> 선택 불가 (용량 초과)")

   
    backtrack_steps = []

    def backtrack(index=0, current_weight=0, current_value=0):
        backtrack_steps.append(f"IDX:{index}, 무게:{current_weight}, 가치:{current_value}")

        if index == num_items:
            return current_value

        best_value = current_value

        
        if current_weight + weights_list[index] <= knapsack_capacity:
            best_value = max(
                best_value,
                backtrack(index + 1, current_weight + weights_list[index], current_value + values_list[index])
            )

    
        best_value = max(best_value, backtrack(index + 1, current_weight, current_value))

        return best_value

    backtracking_total_value = backtrack()

   
    st.markdown("알고리즘 결과 비교")
    col_greedy, col_dp, col_backtracking = st.columns(3)

    with col_greedy:
        st.markdown(f"""
        <div style="background:#ffecec; padding:15px; border-radius:10px; text-align:center;">
            <h3 style="color:#ff4d4d;">그리디</h3>
            <p><b>총 가치:</b> {greedy_total_value}</p>
        </div>
        """, unsafe_allow_html=True)

    with col_dp:
        st.markdown(f"""
        <div style="background:#e6ffe6; padding:15px; border-radius:10px; text-align:center;">
            <h3 style="color:#33cc33;">동적계획법</h3>
            <p><b>총 가치:</b> {dp_total_value}</p>
        </div>
        """, unsafe_allow_html=True)

    with col_backtracking:
        st.markdown(f"""
        <div style="background:#e6f0ff; padding:15px; border-radius:10px; text-align:center;">
            <h3 style="color:#3366ff;">백트래킹</h3>
            <p><b>총 가치:</b> {backtracking_total_value}</p>
        </div>
        """, unsafe_allow_html=True)

    
    result_data = {
        "알고리즘": ["그리디", "동적계획법", "백트래킹"],
        "총 가치": [greedy_total_value, dp_total_value, backtracking_total_value]
    }
    result_df = pd.DataFrame(result_data)
    st.markdown("결과 요약 표")
    st.table(result_df)

   
    st.markdown("알고리즘 탐색 과정")

    with st.expander("그리디 탐색 과정"):
        st.text("\n".join(greedy_steps))

    with st.expander("동적계획법 탐색 과정"):
        st.text("\n".join(dp_steps))

    with st.expander("백트래킹 탐색 과정"):
        st.text("\n".join(backtrack_steps))
