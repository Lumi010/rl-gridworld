# A 10-minute GridWorld experiment

**Question:** When does the shortest route stop being the best route for an agent?

## 1. Predict

Open the example maze. Its shortest route visits three hazard tiles. Agent A loses 0.2 extra points for each visit and Agent B loses 10. Both lose one point per turn and gain 18 at the goal. Draw or describe the route you expect each agent to learn.

## 2. Observe

Train and compare. Play the routes together. With the default settings, A finishes in 9 steps with 3 hazard visits. B takes 11 steps with no hazard visits. Both reach the goal, so the success rate alone hides the difference.

## 3. Change one thing

Set Agent B's hazard cost equal to Agent A's. Keep the seed and all other settings fixed. Retrain. The two arms should now reproduce the same results because they have the same rewards and the same random streams.

## 4. Add uncertainty

Increase the slip chance to 20% and run the comparison again. Watch whether the illustrated routes match the average outcome. Explain why you want several evaluations when movement is stochastic. Compare average hazard visits and successful path lengths with goal count.

## 5. Share a challenge

Draw a maze with two plausible routes. Predict each policy's behaviour, copy the experiment link, and send it to a classmate. Ask them to identify which reward changes would make the safer route worth taking.

## Optional experiment

Open **Advanced settings** and copy Agent A to Agent B. Give B a learning rate of zero. Keep rewards and test conditions matched. Compare the learning curves and explain why B can occasionally reach the goal even with a frozen Q-table. When actions have equal value, the greedy policy breaks ties at random.

A reward specifies which outcomes get credit. An agent optimises the scores it receives. Human priorities such as avoiding a hazard need to appear in those scores or in a separate constraint.
