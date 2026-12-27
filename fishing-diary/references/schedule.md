# Picking up photos automatically

A scheduled task can find new fish photos and log them. Agree on the source and the time with the user before you create the task.

## Source

- **Google Drive folder:** a sync app on the phone copies photos to a folder, and the task reads the new ones. No computer needs to be on. First check with one photo that the location survives, because some apps remove it. Tell the user if the setup copies every photo on the phone to Drive.
- **Google Photos in a browser:** needs browser tools and the user's own sign-in. The search `https://photos.google.com/search/fish` finds the fish, and the map link in a photo's details gives the coordinates. They can be Google's estimate. Don't sign in for the user.

The Google Photos API doesn't work for this: it doesn't give access to the whole library, and photos picked by hand come without a location.

## Instructions for the task

Fill in the parts in square brackets:

> Update the fishing diary by following the fishing-diary skill. Spreadsheet: [link]. Photo source: [folder or service].
>
> 1. Go through the photos added to the source since the last run. Compare the file name, date and time with the Catches tab so that nothing is logged twice.
> 2. Log the fish photos and skip the rest.
> 3. Fill in empty weather and depth fields on earlier rows if the coordinates are known.
> 4. Ask about unclear catches in one message: a missing location, an uncertain species or an unknown angler.
> 5. If nothing was added or filled in, don't send a message.
