"""The made-up handbook of lesson 0: 20 notes of a company that does not exist (Norvane). Every name and value is invented for this lesson, so no model can have read them.
Each note has two versions that differ in one value, `first` and `second`. Each version of the value gives one claim, so whichever version the library holds, one of the two claims is
supported and the other contradicted: 40 claims, 20 of each, and "always Supported" is right on exactly 20. The values were chosen as equally ordinary; nobody tuned them on wren's answers.
Reworded on 2026-12-23, after a review and before the rerun: six claims about a limit ("orders above 7,500 euros need two managers") followed from the note that was meant to contradict them (above 3,000). They now name the limit itself."""
F = [  # name, title, note with {}, claim with {}, open question, first, second
 ('freezer', 'Cold storage', 'The sample freezer in room B12 is kept at minus {} degrees Celsius.', 'The sample freezer in Norvane\'s room B12 is kept at minus {} degrees Celsius.', 'At what temperature is the sample freezer in Norvane\'s room B12 kept?', '70', '55'),
 ('visitors', 'Visitors', 'Visitors sign in at the {} desk and wear a yellow badge.', 'Visitors to Norvane sign in at the {} desk.', 'At which desk do visitors to Norvane sign in?', 'north', 'harbour'),
 ('travel', 'Travel costs', 'Travel costs must be claimed within {} days of the last day of the trip.', 'At Norvane, the deadline for claiming travel costs is {} days after the last day of the trip.', 'Within how many days must travel costs be claimed at Norvane?', '45', '20'),
 ('backup', 'Backups', 'The orders database is backed up every {} hours.', 'Norvane\'s orders database is backed up every {} hours.', 'How often is Norvane\'s orders database backed up?', '6', '8'),
 ('oncall', 'On call', 'The on-call engineer changes every {} at noon.', 'At Norvane, the on-call engineer changes every {}.', 'On which day does the on-call engineer change at Norvane?', 'Tuesday', 'Thursday'),
 ('returns', 'Returns', 'A customer can return a Corvit pump within {} days.', 'The time limit for returning a Corvit pump to Norvane is {} days.', 'Within how many days can a customer return a Corvit pump to Norvane?', '40', '25'),
 ('pump', 'Pump', 'The Corvit pump moves {} litres of water a minute at full speed.', 'Norvane\'s Corvit pump moves {} litres of water a minute at full speed.', 'How many litres of water a minute does Norvane\'s Corvit pump move at full speed?', '34', '52'),
 ('approval', 'Buying', 'Orders above {} euros need the approval of two managers.', 'At Norvane, the amount above which an order needs the approval of two managers is {} euros.', 'Above what amount do orders at Norvane need the approval of two managers?', '3,000', '7,500'),
 ('release', 'Releases', 'New versions of the control app are released on the {} Monday of the month.', 'Norvane releases new versions of its control app on the {} Monday of the month.', 'On which Monday of the month does Norvane release new versions of its control app?', 'second', 'third'),
 ('logs', 'Logs', 'Logs of the control app are deleted after {} days.', 'Norvane deletes the logs of its control app after {} days.', 'After how many days does Norvane delete the logs of its control app?', '21', '60'),
 ('canteen', 'Canteen', 'The canteen on the {} floor closes at half past two.', 'Norvane\'s canteen is on the {} floor.', 'On which floor is Norvane\'s canteen?', 'fourth', 'second'),
 ('mentor', 'New colleagues', 'Every new colleague has a mentor for the first {} weeks.', 'A new colleague at Norvane has a mentor for {} weeks in all.', 'For how many weeks does a new colleague at Norvane have a mentor?', '10', '6'),
 ('alarm', 'Alarms', 'A pressure alarm sounds when the test bench passes {} bar.', 'The pressure above which the alarm of Norvane\'s test bench sounds is {} bar.', 'At what pressure does the alarm of Norvane\'s test bench sound?', '9', '14'),
 ('filter', 'Filters', 'The filter of the Corvit pump is changed every {} months.', 'The filter of Norvane\'s Corvit pump is changed every {} months.', 'How often is the filter of Norvane\'s Corvit pump changed?', '5', '9'),
 ('language', 'Meetings', 'Notes of the weekly planning meeting are written in {}.', 'Norvane writes the notes of its weekly planning meeting in {}.', 'In which language does Norvane write the notes of its weekly planning meeting?', 'Danish', 'Dutch'),
 ('warehouse', 'Warehouse', 'Spare parts are kept in the warehouse in {}.', 'Norvane keeps its spare parts in a warehouse in {}.', 'In which city is the warehouse where Norvane keeps its spare parts?', 'Aarhus', 'Ghent'),
 ('password', 'Accounts', 'Passwords of the test bench are changed every {} days.', 'At Norvane, the passwords of the test bench are changed every {} days.', 'How often are the passwords of the test bench changed at Norvane?', '80', '50'),
 ('support', 'Support', 'The support line answers calls until {} in the evening.', 'Norvane\'s support line answers calls until {} in the evening.', 'Until what time does Norvane\'s support line answer calls?', 'seven', 'nine'),
 ('training', 'Safety', 'The safety course is repeated every {} months.', 'At Norvane, the safety course is repeated every {} months.', 'How often is the safety course repeated at Norvane?', '18', '30'),
 ('budget', 'Books and courses', 'Each colleague may spend {} euros a year on books and courses.', 'The most that a colleague at Norvane may spend on books and courses is {} euros a year.', 'How much may each colleague at Norvane spend a year on books and courses?', '650', '900'),
]
NAMES = [f[0] for f in F]
def library(version, without=None):
    """{name: (title, text)}; version 0: every note as first written, 1: as changed later."""
    return {f[0]: ('Norvane handbook, ' + f[1].lower(), f[2].format(f[5 + version])) for f in F if f[0] != without}
CLAIMS = [(f[0], v, f[3].format(f[5 + v])) for f in F for v in (0, 1)]          # (note, which version it agrees with, text)
QUESTIONS = [(f[0], f[4]) for f in F]
def label(claim, version): return 'SUPPORT' if claim[1] == version else 'CONTRADICT'
