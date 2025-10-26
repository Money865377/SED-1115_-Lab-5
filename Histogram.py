import matplotlib.pyplot as plt

# Manually entered data
times = [14, 15, 16, 15, 13, 17, 15]

# Create histogram
plt.hist(times, bins=range(min(times), max(times)+2), edgecolor='black')
plt.xlabel("Estimated Time (seconds)")
plt.ylabel("Number of Trials")
plt.title("15-Second Perception Game Histogram")

# Save the histogram as an image
plt.savefig("histogram_manual.png")  # Can also use .jpg
plt.show()
