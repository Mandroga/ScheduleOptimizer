from schedule_optimizer import *


tasks = {
'Exame AM':
{
'objectives': {
'revisions': 2,
'multivarirate normal': 2,
'PCA':2,
'Robust':2,
'Robust2': 2,
'Outlier':2,
'CCA': 4,
'Classification': 8, # 24h
'Exams':8 # 32h
},
'deadline': '2026-02-04'
},
'Exame DL':
{
'objectives': {
'Intro-1': 2,
'Linear-2': 2,
'Linear2-3': 3,
'NNs-4': 4,
'NNS2-5': 3,
'Representation learning-6': 6,
'CNNs-7': 6,
'RNNs-8': 6,
'seq-to-seq-9': 5,
'attention/transformers-10': 6,
'Self-supervised and large pretrained models-11': 8,
'Deep generative models-12': 12,
'Uncertainty, Explainability and Fairness-13': 10,
'Exams': 10 # 80h
},
'deadline': '2026-02-05'
},
}

tasks['Exame AM']['objectives'] = {t:v*0.5 for t,v in tasks['Exame AM']['objectives'].items()}
tasks['Exame DL']['objectives'] = {t:v*0.75 for t,v in tasks['Exame DL']['objectives'].items()}

availability = {
'default':6, 
'weekend default':6,
}

ferias_andorra = from_to('2026-01-21', '2026-01-25', 2)

availability.update(ferias_andorra)


if 1:
    start_date = datetime.now().date()
else:
    start_date = datetime(2026, 1, 15).date()

schedule_availability(start_date, tasks, availability)

schedule_optimizer_f(start_date, tasks, availability)




