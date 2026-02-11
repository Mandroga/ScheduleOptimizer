# pip install pulp
from math import floor
import pulp as pl
from datetime import datetime, timedelta

def schedule_optimizer_solver(O, A, Tf ):
    tasks = O.keys()

    m = pl.LpProblem("schedule_optimizer", pl.LpMinimize)   # or pl.LpMaximize

    tasks_to_days = {tasK: list(range(0, Tf[tasK]+1)) for tasK in tasks}
    days_to_tasks = {j: [tasK for tasK in tasks if j in tasks_to_days[tasK]] for j in range(0, max(Tf.values())+1)}

    horizon = max(Tf.values())
    days = list(range(0, horizon + 1))


    H = pl.LpVariable("H_max_daily_hours", lowBound=0, cat="Continuous")
   
    x = {}
    #define hours worked per task per day
    for i in tasks:
        for j in tasks_to_days[i]:
            x[(i,j)] = pl.LpVariable(f"x_{i}_{j}", lowBound=0, cat="Continuous")
    
    #works task that day
    y = {}
    for i in tasks:
        for j in tasks_to_days[i]:
            y[(i, j)] = pl.LpVariable(f"y_{i}_{j}", cat="Binary")


    #task completion constraints
    for i in tasks:
        m += pl.lpSum([x[(i,j)] for j in tasks_to_days[i]]) == O[i], f"task_completion_{i}"
    
    #daily availability constraints
    for j in days:
        tasks_day_j = days_to_tasks[j]
        daily_work = pl.lpSum([x[(i,j)] for i in tasks_day_j]) 
        m += daily_work <= A[j], f"daily_availability_{j}"
        m += daily_work <= H, f"peak_limit_{j}" 
    #objective function: minimize total idle time

    for i in tasks:
        for j in tasks_to_days[i]:
            # Se y[i,j] = 0 → x[i,j] = 0
            m += x[(i, j)] <= A[j] * y[(i, j)], f"link_up_{i}_{j}"

            # Se y[i,j] = 1 → x[i,j] ≥ 1
            m += x[(i, j)] >= 1 * y[(i, j)], f"link_low_{i}_{j}"


    m += H

    # Solve
    m.solve(pl.PULP_CBC_CMD(msg=False))

    print("Status:", pl.LpStatus[m.status])
    if pl.LpStatus[m.status] != "Optimal":
        return None

    print("Minimized peak daily hours H =", float(pl.value(H)))

    # Print schedule
    print("\n=== Schedule ===")
    for j in days:
        avail = A.get(j, 0)
        worked = sum(float(pl.value(x[(i, j)]) or 0.0) for i in days_to_tasks[j])

        # Print only days with work (remove the if if you want all days)
        if worked > 1e-9:
            w_hours = floor(worked)
            w_minutes = round((worked-w_hours)*60)
            print(f"Day {j} - {datetime.now().date() + timedelta(days=j)} - {avail} hours available - work {w_hours}h{w_minutes}m")

            for i in days_to_tasks[j]:
                v = float(pl.value(x[(i, j)]) or 0.0)
                if v > 1e-9:
                    hours = floor(v)
                    minutes = round((v-hours)*60)
                    print(f"  {i}: {hours}h{minutes}m")

    return {(i, j): float(pl.value(var) or 0.0) for (i, j), var in x.items()}

def schedule_optimizer_pre(start_date, tasks, availability):
    O = {}
    Tf = {}
    A = {}

    date_format = "%Y-%m-%d"

    for task, details in tasks.items():
        total_hours = sum(details['objectives'].values())
        O[task] = total_hours

        deadline_date = datetime.strptime(details['deadline'], date_format).date()
        delta_days = (deadline_date - start_date).days
        Tf[task] = delta_days if delta_days >= 0 else 0

    max_deadline = max(Tf.values())

    for day_offset in range(max_deadline + 1):
        current_date = start_date + timedelta(days=day_offset)
        date_str = current_date.strftime(date_format)
        print(date_str)
        if date_str in availability:
            print('yes')
            A[day_offset] = availability[date_str]
        elif current_date.weekday() >= 5:  # Saturday=5, Sunday=6
            A[day_offset] = availability.get('weekend default', 0)
        else:
            A[day_offset] = availability.get('default', 0)

    return O, A, Tf

def schedule_optimizer_f(start_date, tasks, availability):
    '''
    tasks: dict - {task1: {objectives: {obj1: hours, obj2: hours...}, deadline: 'YYYY-MM-DD'}, task2:...}
    availability: dict - {'default': hours, 'weekend default': hours, 'YYYY-MM-DD': hours...}
    '''
    O, A, Tf = schedule_optimizer_pre(start_date, tasks, availability)
    return schedule_optimizer_solver(O, A, Tf )

def schedule_availability(start_date, tasks, availability):
    #prints available hours until deadlines
    O, A, Tf = schedule_optimizer_pre(start_date, tasks, availability)
    days = [0]+list(Tf.values())
    print("=== Availability until deadlines ===")  
    for i in range(len(days)-1):
        day_start = days[i]
        day_end = days[i+1]
        total_avail = sum(A.get(j, 0) for j in range(day_start, day_end + 1))
        print(f"From day {day_start} to day {day_end}: {total_avail} hours available")  
    print("Total available hours until last deadline:", sum(A.get(j, 0) for j in range(0, max(Tf.values()) + 1)))


def from_to(start_date: str, end_date: str, time: int) -> dict:
    start = datetime.strptime(start_date, "%Y-%m-%d").date()
    end = datetime.strptime(end_date, "%Y-%m-%d").date()

    if start > end:
        raise ValueError("start_date must be before or equal to end_date")

    result = {}
    current = start

    while current <= end:
        result[current.strftime("%Y-%m-%d")] = time
        current += timedelta(days=1)

    return result
