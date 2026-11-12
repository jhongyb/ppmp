  $('#addItemModal').on('show.bs.modal', function (event) {
    var button = $(event.relatedTarget); // Button that triggered the modal
    var itemId = button.data('id');      // Extract info from data-* attributes
    var itemName = button.data('name');
    
    // Update the form inputs inside the modal
    var modal = $(this);
    modal.find('input[name="itemnumber"]').val(itemId);
    modal.find('input[name="itemdescription"]').val(itemName);
});